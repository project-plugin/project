"""Synthetic acceptance cases. No credentials, customer data or external servers."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import knowledge as k
import map_notes as notes
import map_render as paint
import map_flow as flow
import map_sources as sources


def subject(i, name="출고 수량 확인"):
    return dict(id=i, title=name, type="work", links=[["소속", "home"]])


def event(stage, note, **extra):
    return dict(stage=stage, project="shop", note=note, **extra)


def example():
    return dict(id="shop", title="출고", repos=[], notes=[subject("work")],
                security="internal", audience="internal", authorized=True, enabled=True, protected=[])


def tracked(i, kind, target, **extra):
    return dict(id=i, type=kind, title=i, source="https://example.invalid/docs/"+i,
                links=[["관련된다" if kind == "retro" else "참조한다", target]], **extra)


class SkillFlowTest(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root = Path(d.name).resolve()
        self.m = example()
        self.out = self.root / "map"

    def apply(self, mode="apply"):
        return k.run(self.m, self.root, "map", mode)

    def snapshot(self):
        return {p.relative_to(self.root): p.read_bytes() for p in self.root.rglob("*") if p.is_file()}

    def repo(self, name):
        path = self.root/name
        path.mkdir()
        def git(*cmd):
            return subprocess.check_output(["git", "-C", path, *cmd], text=True).strip()
        git("init", "-q")
        git("remote", "add", "origin", "https://example.invalid/team/"+name+".git")
        (path/"src").mkdir()
        (path/"src/order.py").write_text("def check():\n    return send_order()\n")
        (path/"backup").mkdir()
        (path/"backup/old.py").write_text("def deprecated(): pass\n")
        git("add", ".")
        git("-c", "user.name=Test", "-c", "user.email=test@example.invalid",
            "-c", "commit.gpgSign=false", "commit", "-qm", "sample")
        return dict(key=name, name=name, path=str(path), sha=git("rev-parse", "HEAD"),
                    url="https://example.invalid/team/"+name, include=["*.py"])

    def test_cli_single_work_across_seven_skills(self):
        repository=self.repo("app")
        docs=self.root/"docs"
        docs.mkdir()
        config=docs/"project.toml"
        config.write_text('[project]\nname="shop"\n[workspace]\nrepos=["app","docs"]\n'
                          '[git]\nhost="example.invalid"\nledger_repo="docs"\n'
                          '[data]\nprotected_globs=["*.private"]\n')
        f=self.root/"inputs.json"
        e=self.root/"stage.json"
        def cli(mode,*args):
            out=subprocess.check_output([sys.executable,str(Path(k.__file__)),mode,
                                        "--manifest",f,*args],text=True)
            return json.loads(out)
        def record(stage,row,**kw):
            e.write_text(k.dump(event(stage,row,**kw)))
            cli("record","--event",e)
        self.assertFalse(cli("init","--config",config,"--repo","app")["enabled"])
        data=json.loads(f.read_text())
        data.update(enabled=True,authorized=True)
        data["repos"][0].update(include=["src/*.py"],files={"src/order.py":{
            "id":"handler","links":[["구현한다","quantity"]]}})
        f.write_text(k.dump(data))
        record("brief",subject("dispatch"))
        record("brief",tracked("req","requirement","dispatch",requirement="request/R1"))
        record("council",dict(tracked("decision","decision","req",status="채택",approval="approved"),
                             links=[["적용한다","dispatch"],["판단 근거로 삼는다","req"]]))
        record("milestone",tracked("batch","package","dispatch",slug="check-order",ledger="docs#9"))
        self.assertEqual(cli("resolve","--name","check-order")["selected"],["shop","docs#9","check-order"])
        record("design",dict(tracked("quantity","feature","dispatch"),links=[["구체화한다","dispatch"]]))
        args=("--vault",docs,"--folder","wiki")
        self.assertGreater(cli("apply",*args)["applied"],0)
        record("close",tracked("retro","retro","handler",status="승인",approval="confirmed"),merged=True)
        self.assertGreater(cli("apply",*args)["applied"],0)
        self.assertEqual(cli("check",*args)["changes"],0)
        self.assertEqual(cli("find","--name","check","--to","dispatch"),
                         ["handler","quantity","dispatch"])
        self.assertEqual(cli("find","--name","req","--to","retro")[0],"req")

    def test_f_pl_28_ac1_init(self):
        self.m["enabled"] = False
        self.assertEqual(self.apply()["applied"], 0)
        self.assertFalse(self.snapshot())
        self.m["enabled"] = True
        self.assertGreater(self.apply("preview")["changes"], 0)
        self.assertFalse(self.snapshot())
        self.assertGreater(self.apply()["applied"], 0)
        (self.root/"private.md").write_text("manual")
        before = self.snapshot()
        self.assertEqual(self.apply()["applied"], 0)
        self.assertEqual(before, self.snapshot())
        self.assertEqual(len(list(self.out.rglob("업무 지도.md"))), 1)
        (self.out/"업무 지도.md").write_text("edited")
        with self.assertRaisesRegex(ValueError,"업무 지도.md"):
            self.apply("preview")
        self.assertEqual((self.out/"업무 지도.md").read_text(), "edited")

    def test_read_scope(self):
        for extra in [dict(authorized=False), dict(audience="public")]:
            m = dict(self.m, **extra)
            with self.assertRaises(ValueError):
                k.query(m, "work")
            with self.assertRaises(ValueError):
                flow.resolve([m], "work")
            with self.assertRaises(ValueError):
                flow.transfer(m, event("brief", subject("other")))
        preview = self.apply("preview")
        self.assertEqual(preview["added"], preview["changes"])
        self.apply()
        protected = self.out/"업무 지도.md"
        original = Path.read_bytes
        def watch(path):
            self.assertNotEqual(path, protected)
            return original(path)
        self.m["protected"] = ["map/업무 지도.md"]
        with patch.object(Path, "read_bytes", watch), self.assertRaises(ValueError):
            self.apply()

    def test_canvas_editor_reserialization(self):
        self.apply()
        path = self.out/"지도/과제 개요.canvas"
        data = json.loads(path.read_bytes())
        path.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":"), sort_keys=True))
        self.assertEqual(self.apply("check")["changes"], 0)
        next(n for n in data["nodes"] if n["type"] == "file")["x"] -= 600
        path.write_text(json.dumps(data))
        self.apply()
        self.assertEqual(json.loads(path.read_bytes())["nodes"][-2]["x"], data["nodes"][-2]["x"])

    def test_f_pl_28_ac2_brief(self):
        m=example()
        for i in "AB":
            r=tracked(i,"requirement","work",requirement=i+"/R1")
            r.update(title="출고 확인", aliases=["수량을 확인한다" if i=="A" else "날짜를 확인한다"])
            m=flow.transfer(m,event("brief",r))
        m=flow.transfer(m,event("brief",dict(m["notes"][1],title="출고 수량을 확인한다")))
        self.assertEqual(len(k.query(m,"출고 확인")),2)
        for name in ["A/R1","출고 수량을 확인한다","수량을 확인한다","A"]:
            self.assertEqual(k.query(m,name)[0]["id"],"A")

    def test_f_pl_28_ac3_council(self):
        m=example()
        m["notes"].extend([subject("other"), tracked("R1","requirement","work")])
        m["notes"][1]["links"].append(["요구를 충족한다","R1"])
        for i,status in enumerate(["제안","기각","채택"]):
            r=tracked("d"+str(i),"decision","work",status=status,approval="회의 승인" if i==2 else "")
            r.update(links=[["적용한다","work"],["판단 근거로 삼는다","R1"]],aliases=["회의"])
            m=flow.transfer(m,event("council",r))
        self.assertEqual(len(k.query(m,"회의")),3)
        self.assertEqual([x["id"] for x in k.query(m,"회의",approved=True)],["d2"])
        self.assertEqual([t for verb,t in m["notes"][-1]["links"] if verb=="적용한다"],["work"])
        m["notes"].insert(1, dict(tracked("f-other","feature","other"),links=[["구체화한다","other"]]))
        self.assertEqual(k.query(m, "f-other", "d2"), [])
        self.assertEqual(k.query(m, "d2", "f-other"), [])
        ns, files, _, _ = k.build(m, {}, "map/", {})
        self.assertIn("· 후보", next(x for x in files[ns["d0"]["path"]].splitlines() if "적용한다" in x))
        self.assertEqual(k.query(m,"other","d2"), [])
        self.assertEqual(k.query(m,"d2","other"), [])
        self.assertEqual(k.query(m,"work","d2", details=True)["edges"],
                         [dict(origin="d2", relation="적용한다", target="work")])
        m["notes"][-1]["approval"]=""
        with self.assertRaises(ValueError):
            k.query(m,"회의",approved=True)

    def test_f_pl_28_ac4_milestone(self):
        m=example()
        for i in "ab":
            row=tracked("pkg-"+i,"package","work",slug="ship-"+i,ledger="team/docs#"+i)
            row["title"]="출고 확인"
            m=flow.transfer(m,event("milestone",row))
        self.assertIsNone(flow.resolve([m],"출고 확인")["selected"])
        other=dict(m,id="other")
        self.assertIsNone(flow.resolve([m,other],"ship-a")["selected"])
        self.assertEqual(flow.resolve([m,other],"ship-a","shop")["selected"][1],"team/docs#a")
        renamed=flow.transfer(m,event("milestone",dict(row,title="새 이름")))
        self.assertEqual(flow.resolve([renamed],"새 이름"),flow.resolve([m],"ship-b"))
        with self.assertRaises(ValueError):
            flow.transfer(m,event("milestone",dict(row,slug="bad-change")))

    def test_f_pl_28_ac5_design(self):
        m=example()
        for i in "ab":
            repo=self.repo(i)
            feature=tracked("feature-"+i,"feature","work",aliases=[i+"#7",i+"-AC1"])
            feature["links"]=[["구체화한다","work"]]
            m=flow.transfer(m,event("design",feature))
            repo["files"]={"src/order.py":{"id":"code-"+i,"links":[["구현한다",feature["id"]]]}}
            m["repos"].append(repo)
        p,graph=notes.load(m,{})
        self.assertEqual(len(notes.lookup(graph,"check")),2)
        for i in "ab":
            target="code-"+i
            self.assertIn("/"+i+"/-/blob/",graph[target]["source"])
            self.assertEqual(k.query(m,i+"-AC1",target),["feature-"+i,target])
            self.assertEqual(k.query(m,target,i+"#7"),[target,"feature-"+i])
        graph["code-a"]["links"].append(["호출한다","code-b"])
        with self.assertRaises(ValueError):
            notes.validate(graph,p["repos"])

    def test_file_and_symbol_call_proof(self):
        repo = self.repo("source")
        self.m["repos"] = [repo]
        self.m["notes"].append(tracked("api", "api", "work"))
        for anchor in (True, False):
            meta = dict(id="caller", links=[["호출한다", "api"]])
            if anchor:
                meta.update(match="def check(", type="code", title="요청 확인")
            repo["files"] = {"src/order.py": dict(anchors=[meta]) if anchor else meta}
            for bad in [True, {}, {"api":"missing"}, {"api":"e"}]:
                meta["call_evidence"] = bad
                with self.assertRaises(ValueError):
                    notes.load(self.m, {})
            meta["call_evidence"] = {"api": "return send_order()"}
            ns, files, _, _ = k.build(self.m, {}, "map/", {})
            line = next(x for x in files[ns["caller"]["path"]].splitlines() if "호출한다" in x)
            self.assertIn("#L2)", line)
            self.assertIn("확인", line)

    def test_f_pl_28_ac6_links(self):
        repo=self.repo("a")
        self.m["repos"]=[repo]
        self.assertEqual([x[0] for x in sources.inventory(repo,[])],["src/order.py"])
        with self.assertRaisesRegex(ValueError,"origin"):
            list(sources.inventory(dict(repo,url="https://example.invalid/other/repo"),[]))
        repo["include"]=["backup/*"]
        with self.assertRaises(ValueError):
            list(sources.read_snapshot(repo,[]))
        repo["include"]=["*.py"]
        self.apply()
        self.apply("check")
        (self.out/"unmanaged.md").touch()
        with self.assertRaises(ValueError):
            self.apply("check")
        for extra in [subject("work"),dict(subject("bad"),links=[["소속","missing"]]),
                      dict(subject("bad"),links=[["구현한다","work"]]),
                      dict(subject("bad"),links=[["포함한다","work"]]),
                      dict(subject("bad"),links=[["판단 근거로 삼는다","work"]]),
                      dict(subject("bad"),links=[["관련된다","work"]]),
                      dict(subject("bad"),links=[]),dict(subject("bad"),type="feature")]:
            with self.subTest(row=extra),self.assertRaises(ValueError):
                notes.load(dict(example(),notes=[subject("work"),extra]),{})
        notes.load(dict(example(),notes=[]),{})

    def test_f_pl_28_ac7_colors(self):
        repos={str(i):"repo"+str(i) for i in range(15)}
        first=paint._palette(repos,{})
        self.assertEqual(len(set(first.values())),15)
        self.assertEqual(first,paint._palette(dict(reversed(repos.items())),{}))
        more=paint._palette(dict(repos,new="next",extra="end"),first)
        self.assertEqual(len(set(more.values())),17)
        self.assertTrue(first.items() <= more.items())
        self.assertIn(next(paint._wheel()),more.values())
        with self.assertRaisesRegex(ValueError,"미리보기"):
            paint._palette(repos,dict(first,other=first["0"]))
        repo=self.repo("one")
        self.m["repos"]=[repo]
        self.m["notes"].extend([tracked("sample","test","work",repo="one"),
                                tracked("api","api","work",repo="one")])
        prior={"colorGroups":[paint_rule("other/"),paint_rule("independent/")],"search":"private"}
        saved=deepcopy(prior)
        ns,fs,state,cfg=k.build(self.m,{},"map/",prior)
        self.assertEqual(prior,saved)
        self.assertEqual(cfg["colorGroups"][:2],saved["colorGroups"])
        self.assertEqual(cfg["search"],"private")
        for i,c in [("sample","#EE70A6"),("api","#F08B36")]:
            self.assertEqual(c,state["colors"][i])
            self.assertEqual(c,paint.first_color(cfg["colorGroups"],state["paths"][i]))
            self.assertIn(c,fs[paint.LEGEND])
            self.assertNotEqual(c,state["palette"]["one"])
        with self.assertRaisesRegex(ValueError,"미리보기"):
            paint.merge_graph({"colorGroups":[paint_rule("map/")]},state)
        self.m["notes"].append(tracked("u","unknown","work"))
        self.assertEqual(self.apply("preview")["unknown"],1)
        with self.assertRaises(ValueError):
            self.apply()

    def test_graph_conflict_preview(self):
        folder = self.root/".obsidian"
        folder.mkdir()
        graph = folder/"graph.json"
        graph.write_text(k.dump({"colorGroups":[{"query":"tag:#todo","color":{"rgb":1}}]}))
        before = self.snapshot()
        proposal = self.apply("preview")
        self.assertEqual(proposal["conflicts"], 1)
        self.assertTrue(proposal["proposed_rules"])
        self.assertEqual(proposal["applied"], 0)
        for mode in ("apply", "check"):
            with self.assertRaises(ValueError):
                self.apply(mode)
        self.assertEqual(before, self.snapshot())

    def check_competing_routes(self):
        repo = self.repo("source")
        self.m["repos"] = [repo]
        self.m["notes"].append(tracked("api", "api", "work"))
        test = tracked("test", "test", "caller")
        test["links"] = [["검증한다", "caller"]]
        self.m["notes"].append(test)
        for name in ("z-feature", "a-feature"):
            feature = tracked(name, "feature", "work")
            feature["links"] = [["구체화한다", "work"]]
            self.m["notes"].append(feature)
        links = [["호출한다", "api"], ["구현한다", "z-feature"], ["구현한다", "a-feature"]]
        repo["files"] = {"src/order.py": dict(id="caller", links=links,
                                              call_evidence={"api": "return send_order()"})}
        direct = tracked("direct", "test", "api")
        direct["links"].append(["검증한다", "a-feature"])
        self.m["notes"].append(direct)
        for case in ("original", "reversed"):
            _, graph = notes.load(self.m, {})
            expected = ["work", "a-feature", "caller"]
            longer = [*expected, "test"]
            shorter = ["work", "a-feature", "direct"]
            for path in (expected, expected[::-1], longer, longer[::-1], shorter, shorter[::-1]):
                actual = notes.route(graph, path[0], path[-1])
                print("map-path", json.dumps(dict(case=case, expected=path, actual=actual)))
                self.assertEqual(actual, path)
            self.assertEqual(notes.route(graph, "caller", "api"), ["caller", "api"])
            links.reverse()
            self.m["notes"].reverse()
        links[:] = [["호출한다", "api"]]
        _, graph = notes.load(self.m, {})
        self.assertEqual(notes.route(graph, "work", "caller"), ["work", "api", "caller"])

    def check_map(self, prefix, case, expected, actual):
        print(prefix, json.dumps(dict(case=case, expected=expected, actual=actual), ensure_ascii=False))
        self.assertEqual(actual, expected)

    def check_map_controls(self, graph, files, state):
        # Use the same observers on the clean graph and one fault at a time.
        cards = [n for n in json.loads(files[state["maps"]["home"]])["nodes"] if n["type"] == "file"]
        for card in cards:
            card.pop("color", None)
        def metrics(ns, nodes):
            return [int(len(notes.adjacency(ns)["home"]) == len(ns)-1),
                    sum(c["file"].removeprefix("map/") not in files for c in nodes),
                    sum(paint._overlaps(a, b) for idx, a in enumerate(nodes) for b in nodes[idx+1:])]
        self.check_map("map-path", "normal", [0,0,0], metrics(graph, cards))
        hub = deepcopy(graph)
        hub["home"]["links"].extend(["참조한다", i] for i in hub if i != "home")
        self.check_map("map-inject", "hub", [1,0,0], metrics(hub, cards))
        missing = deepcopy(cards)
        missing[0]["file"] = "not-found.md"
        self.check_map("map-inject", "missing", [0,1,0], metrics(graph, missing))
        with self.assertRaises(ValueError):
            k.verify_canvas({"x.canvas": json.dumps(dict(nodes=missing, edges=[]))}, "map/")
        overlap = deepcopy(cards)
        overlap[1].update(x=cards[0]["x"], y=cards[0]["y"])
        self.check_map("map-inject", "overlap", [0,0,1], metrics(graph, overlap))

    def check_route_controls(self, graph):
        wanted = ["p/a", "p/afeature", "p/aproof"]
        observed = ["p/"+i for i in notes.route(graph, "a", "aproof")]
        self.check_map("map-path", "scoped", wanted, observed)
        for case, bad in (("other-project", ["p/a", "q/afeature", "p/aproof"]),
                          ("other-work", ["p/a", "p/r1", "p/b", "p/bfeature", "p/bproof"])):
            self.check_map("map-inject", case, True, bad != observed)
        changed = deepcopy(graph)
        changed["d"]["links"].append(["적용한다", "b"])
        self.check_map("map-inject", "extra-decision", ["d","b"], notes.route(changed, "d", "b"))
        changed = deepcopy(graph)
        changed["afeature"]["links"].remove(["구체화한다", "a"])
        changed["a"]["links"].append(["구체화한다", "afeature"])
        edge = notes.describe(changed, ["a", "afeature"])["edges"][0]
        self.check_map("map-inject", "reversed-relation", "a", edge["origin"])

    def test_f_pl_28_ac8_map(self):
        self.check_competing_routes()
        m = dict(example(), notes=[tracked("r1", "requirement", "a")])
        for i, title in zip("ab", ("수량 확인", "날짜 확인")):
            work = subject(i, title)
            work["links"].append(["요구를 충족한다", "r1"])
            feature = tracked(i+"feature", "feature", i)
            feature["links"] = [["구체화한다", i]]
            m["notes"].extend([work, feature])
            repo = self.repo("repo-"+i)
            repo["files"] = {"src/order.py": dict(id=i+"proof", links=[["구현한다", i+"feature"]])}
            m["repos"].append(repo)
        m["notes"].append(dict(tracked("d", "decision", "a", status="채택", approval="ok"),
                               links=[["적용한다","a"],["판단 근거로 삼는다","r1"]]))
        for project in ("p", "q"):
            ns, files, state, _ = k.build(dict(m, id=project), {}, "map/", {})
            self.check_map_controls(ns, files, state)
            if project == "p":
                self.check_route_controls(ns)
            self.assertEqual(notes.route(ns, "bfeature", "d"), [])
            self.assertEqual(notes.route(ns, "d", "bproof"), [])
            self.assertEqual(notes.route(ns, "a", "d"), ["a","d"])
            self.assertEqual(notes.route(ns, "d", "a"), ["d","a"])
            self.assertEqual(notes.route(ns, "d", "b"), [])
            self.assertEqual(notes.route(ns, "b", "d"), [])
            self.assertNotIn("d", {card["id"] for card in json.loads(files[state["maps"]["b"]])["nodes"]})
            for i in "ab":
                wanted = [i, i+"feature", i+"proof"]
                for chain in [wanted, wanted[::-1]]:
                    actual = notes.route(ns, chain[0], chain[-1])
                    self.check_map("map-path", project+"/"+chain[0], chain, actual)
                    self.assertEqual({(e["origin"],e["relation"],e["target"])
                                      for e in notes.describe(ns, actual)["edges"]},
                                     {(i+"feature","구체화한다",i), (i+"proof","구현한다",i+"feature")})
                self.assertEqual(notes.route(ns, i, ("b" if i == "a" else "a")+"proof"), [])
            self.assertTrue(all(n[0] == "소속" for n in notes.index(ns)["home"]))

    def test_f_pl_28_ac9_close(self):
        self.m["notes"].append(subject("untouched","다른 업무"))
        self.apply()
        before=(self.out/"업무/다른 업무.md").read_bytes()
        self.m.update(phase="close",merged=False)
        self.m["notes"][0]["summary"]="변경"
        self.assertEqual(self.apply()["applied"],0)
        retro=tracked("accepted","retro","work",status="승인",approval="승인 근거")
        self.m=flow.transfer(self.m,event("close",retro,merged=True))
        self.m.update(merged=True)
        self.m["notes"].extend([tracked("pending","retro","work"),
                                tracked("past","test","work",run="old",tested_sha="old",status="통과")])
        self.assertGreater(self.apply()["applied"],0)
        self.assertEqual(self.apply()["applied"],0)
        self.assertEqual(before,(self.out/"업무/다른 업무.md").read_bytes())
        ns=notes.load(self.m,{})[1]
        self.assertIn("accepted",ns)
        self.assertNotIn("pending",ns)
        self.assertIn("현재 미확인",ns["past"]["status"])

    def test_diagnostics_and_evidence_levels(self):
        repo = self.repo("source")
        repo["files"] = {"src/order.py":dict(id="reader", links=[["사용한다","data"]])}
        self.m["repos"] = [repo]
        self.m["notes"].extend([tracked("data","data","work"), tracked("test","test","reader")])
        ns, files, state, _ = k.build(self.m, {}, "map/", {})
        self.assertIn("· 후보", next(x for x in files[ns["reader"]["path"]].splitlines() if "사용한다" in x))
        self.assertIn("· 미확인", next(x for x in files[ns["test"]["path"]].splitlines() if "참조한다" in x))
        self.assertEqual(state["excluded"], 1)
        self.m["notes"][-1]["links"] = [["구현한다", "reader"]]
        with self.assertRaisesRegex(ValueError, "wrong relation direction · test · relation 1"):
            notes.load(self.m, {})

    def test_test_result_tracks_repo_revision(self):
        repo = self.repo("service")
        self.m["repos"] = [repo]
        item = tracked("run","test","work",repo="service",run="run-1",tested_sha=repo["sha"],status="통과")
        item["source"] = sources.source(repo, "src/order.py", 1)
        self.m["notes"].append(item)
        self.assertEqual(notes.load(self.m,{})[1]["run"]["status"],"통과")
        subprocess.run(["git","-C",repo["path"],"-c","user.name=Test","-c","user.email=test@example.invalid",
                        "-c","commit.gpgSign=false","commit","--allow-empty","-qm","next"], check=True)
        repo["sha"] = sources.git(Path(repo["path"]), "rev-parse", "HEAD").decode().strip()
        self.assertIn("현재 미확인", notes.load(self.m,{})[1]["run"]["status"])

    def test_f_pl_28_ac10_restore(self):
        self.apply()
        before=self.snapshot()
        for extra in [dict(authorized=False),dict(audience="public"),dict(protected=["map/*"])]:
            with self.assertRaises(ValueError):
                k.run(dict(self.m,**extra),self.root,"map","apply")
            self.assertEqual(before,self.snapshot())
        calls=[]
        original=k.replace
        def fail(path,data):
            original(path,data)
            calls.append(path)
            if len(calls)==2:
                self.assertNotEqual(before,self.snapshot())
                raise OSError("injected")
        self.m["notes"].append(subject("added","새 업무"))
        with patch.object(k,"replace",fail),self.assertRaises(OSError):
            self.apply()
        self.assertGreaterEqual(len(calls),4)
        self.assertEqual(before,self.snapshot())


def paint_rule(path):
    return {"query":f'path:"{path}"',"color":{"a":1,"rgb":1}}
