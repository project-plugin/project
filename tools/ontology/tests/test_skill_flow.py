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
import flow_evidence as evidence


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


def policy_graph(edges):
    """Small adjacency fixture. Colon denotes a declared edge, ~ reference, @ membership."""
    types = dict(W="work", V="work", I="code", T="test", F="feature", R="repo")
    verb = dict(I="구현한다", T="검증한다", F="구체화한다")
    graph = {"W":dict(type="work",links=[])}
    for token in edges.split():
        src, dest = token.replace("~", ":").replace("@", ":").split(":")
        for node in (src,dest):
            graph.setdefault(node, dict(type=types[node[0]],links=[]))
        relation = "참조한다" if "~" in token else "소속" if "@" in token else verb[src[0]]
        graph[src]["links"].append([relation,dest])
    return graph


class SkillFlowTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.observations = []

    @classmethod
    def tearDownClass(cls):
        # Keep unittest's name and outcome on one line for ac_ids.py, even with 2>&1.
        for row in cls.observations:
            print(row, flush=True)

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
        (path/"src/order.py").write_text(f"def check():\n    return send_order()\n# fixture {name}\n")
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
        evidence.initialization(self, dict(example(), notes=[]))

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
        m["notes"][0]["title"]="수량 확인"
        for i in "AB":
            r=tracked(i,"requirement","work",requirement=i+"/R1")
            r.update(title="출고 확인", aliases=["수량을 확인한다" if i=="A" else "날짜를 확인한다"])
            m=flow.transfer(m,event("brief",r))
        m=flow.transfer(m,event("brief",dict(m["notes"][1],title="출고 수량 확인")))
        for key, ids in [("출고 확인", ["A","B"]), ("출고 수량 확인", ["A"]),
                         ("A/R1", ["A"]), ("수량을 확인한다", ["A"]), ("A", ["A"]),
                         ("B/R1", ["B"]), ("날짜를 확인한다", ["B"])]:
            self.check_map("brief-name", key, ids, [r["id"] for r in k.query(m,key)])
        for name in ["A/R1","출고 수량 확인","수량을 확인한다","A"]:
            self.assertEqual(k.query(m,name)[0]["id"],"A")

    def test_f_pl_28_ac3_council(self):
        m=example()
        m["notes"].extend([subject("other"), tracked("R1","requirement","work")])
        for work in m["notes"][:2]:
            work["links"].append(["요구를 충족한다","R1"])
        for i,status in enumerate(["제안","기각","채택"]):
            r=tracked("d"+str(i),"decision","work",summary="중복 입력",status=status,approval="회의 승인" if i==2 else "")
            r.update(links=[["적용한다","work"],["판단 근거로 삼는다","R1"]],aliases=["회의"])
            m=flow.transfer(m,event("council",r))
        self.check_map("council-decision", "all", ["d0","d1","d2"], [r["id"] for r in k.query(m,"회의")])
        self.check_map("council-decision", "approved", ["d2"],
                       [r["id"] for r in k.query(m,"회의",approved=True)])
        self.check_map("council-decision", "targets", ["work"],
                       [t for v,t in m["notes"][-1]["links"] if v=="적용한다"])
        self.check_map("council-decision", "approval", "회의 승인", m["notes"][-1]["approval"])
        self.check_map("council-decision", "reason", "중복 입력", m["notes"][-1]["summary"])
        self.check_map("council-decision", "source", ["d2","R1"], k.query(m,"d2","R1"))
        self.check_map("council-decision", "approved-work", ["work","d2"], k.query(m,"work","d2"))
        self.check_map("council-proof", "other", [], k.query(m,"other","d2"))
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
        returned = []
        with self.assertRaisesRegex(ValueError, "approval evidence required"):
            returned.extend(x["id"] for x in k.query(m, "회의", approved=True))
        self.check_map("council-proof", "rejected before result", 0, returned.count("d2"))

    def test_f_pl_28_ac4_milestone(self):
        m=example()
        for i in ("1","2"):
            row=tracked("pkg-"+i,"package","work",slug="ship-"+i,ledger="team/docs#"+i,
                        feature="F-"+i,issue="app#"+i)
            row["title"]="출고 확인"
            m=flow.transfer(m,event("milestone",row))
        renamed=flow.transfer(m,event("milestone",dict(row,title="새 이름")))
        evidence.packages(self, m, renamed)
        with self.assertRaises(ValueError):
            flow.transfer(m,event("milestone",dict(row,slug="bad-change")))

    def test_f_pl_28_ac5_design(self):
        m=example()
        m["notes"].append(tracked("api","api","work"))
        for i in "ab":
            repo=self.repo(i)
            feature=tracked("feature-"+i,"feature","work",aliases=[i+"#7",i+"-AC1"])
            feature["links"]=[["구체화한다","work"]]
            m=flow.transfer(m,event("design",feature))
            repo["files"]={"src/order.py":{"id":"code-"+i,"links":[["구현한다",feature["id"]]]}}
            meta = repo["files"]["src/order.py"]
            meta["links"].append(["호출한다","api"])
            meta["call_evidence"] = {"api":"return send_order()"}
            m["repos"].append(repo)
        p,graph=notes.load(m,{})
        self.check_map("design-trace", "distinct revisions", 2, len({repo["sha"] for repo in m["repos"]}))
        evidence.design(self, m, graph)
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
        evidence.links(self, example, subject, tracked)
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
        evidence.colors(self, example, tracked)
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
                self.check_map("map-path", case, path, actual)
            self.assertEqual(notes.route(graph, "caller", "api"), ["caller", "api"])
            links.reverse()
            self.m["notes"].reverse()
        links[:] = [["호출한다", "api"]]
        _, graph = notes.load(self.m, {})
        self.assertEqual(notes.route(graph, "work", "caller"), ["work", "api", "caller"])

    def check_map(self, prefix, case, expected, actual):
        row = json.dumps(dict(case=case, expected=expected, actual=actual), ensure_ascii=False)
        self.observations.append(f"{prefix} {row}")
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
        for board in state["maps"].values():
            content=json.loads(files[board])
            all_cards=[n for n in content["nodes"] if n["type"]=="file"]
            self.check_map("map-path", ["all boards",board], [0,0,0], metrics(graph,all_cards))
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

    def check_path_policy(self):
        # Directed input edges, independent expected node order, both input orders.
        chains = [
            ("direct-code", "F1:W I2:F1 T:I2 I2~W T~W", "W F1 I2"),
            ("direct-test", "F1:W I2:F1 T:I2 I2~W T~W", "W F1 I2 T"),
            ("shorter-feature", "F1:W I2:F1 T:I2 I2~W T~W T:F1", "W F1 T"),
            ("crossed-ids", "F1:W I2:F1 T:I2 F2:W I1:F2 T:I1", "W F1 I2 T"),
            ("lexical-ids", "F10:W I2:F10 T:I2 F2:W I1:F2 T:I1", "W F10 I2 T"),
            ("shared-W", "F1:W I2:F1 F2:V I2:F2", "W F1 I2"),
            ("shared-V", "F1:W I2:F1 F2:V I2:F2", "V F2 I2"),
            ("no-feature", "I2~W", "W I2"),
            ("incomplete", "F1:W I2~W", "W I2"),
            ("more-evidence", "I1~W I2~W T~I1 T:I2", "W I2 T"),
            ("equal-evidence", "I1~W I2~W T:I1 T:I2", "W I1 T"),
            ("reference-only", "F1:W I2~F1", "W F1 I2"),
            ("crossed-fallback", "F1~W F2~W I4~F1 I3~F2 T~I4 T~I3", "W F1 I4 T"),
            ("fallback-shortest", "I1~W I2~W T~I1 T:I2 T~W", "W T"),
            ("other-scope", "I2~W F2:V I2:F2 T:F2", ""),
            ("disconnected", "I2@R", ""),
            ("membership", "I1~W I1@R I2@R", ""),
        ]
        for case, edges, answer in chains:
            graph = policy_graph(edges)
            expected = answer.split()
            a, b = (expected[0], expected[-1]) if expected else ("W", "T" if case == "other-scope" else "I2")
            for order in ("original", "reversed"):
                for src, dest, want in [(a, b, expected), (b, a, expected[::-1])]:
                    actual = notes.route(graph, src, dest)
                    self.check_map("map-path", [case, order, src, dest], want, actual)
                    self.check_edges(graph, want, actual, case)
                graph = {i: dict(row, links=row["links"][::-1]) for i,row in reversed(graph.items())}

    def check_edges(self, graph, wanted, actual, case):
        pairs = {frozenset(pair) for pair in zip(wanted, wanted[1:])}
        expected = sorted((i, v, j) for i, row in graph.items() for v,j in row["links"]
                          if frozenset((i,j)) in pairs and v != "소속")
        observed = sorted((e["origin"], e["relation"], e["target"])
                          for e in notes.describe(graph, actual)["edges"])
        self.check_map("map-path", case+"-directions", expected, observed)

    def check_route_controls(self, graph, foreign):
        wanted = ["a", "afeature", "aproof"]
        def observe(data, case, mismatch, scope=None):
            actual = (notes.route(data, "a", "aproof") if scope is None
                      else notes.path_in(data, "a", "aproof", notes.index(data), scope))
            self.check_map("map-inject" if mismatch else "map-path",
                           [case, actual], mismatch, int(actual != wanted))
            self.assertTrue(actual)
            return actual

        observe(graph, "normal", 0)
        mixed = deepcopy(graph)
        mixed["q/afeature"] = dict(deepcopy(foreign["afeature"]), id="q/afeature")
        mixed["aproof"]["links"] = [["구현한다", "q/afeature"]]
        self.assertEqual(observe(mixed, "other-project", 1), ["a", "q/afeature", "aproof"])

        # Fault injection at the scope boundary. Production must refuse the same crossing.
        cross = deepcopy(graph)
        cross["aproof"]["links"] = [["구현한다", "bfeature"]]
        self.check_map("map-path", "shared-requirement", [], notes.route(cross, "a", "aproof"))
        self.assertEqual(observe(cross, "other-work", 1, set(cross)),
                         ["a", "r1", "b", "bfeature", "aproof"])
        changed = deepcopy(graph)
        changed["d"]["links"].append(["적용한다", "b"])
        self.check_map("map-inject", "extra-decision", ["d","b"], notes.route(changed, "d", "b"))
        changed = deepcopy(graph)
        changed["afeature"]["links"].remove(["구체화한다", "a"])
        changed["a"]["links"].append(["구체화한다", "afeature"])
        edge = notes.describe(changed, ["a", "afeature"])["edges"][0]
        self.check_map("map-inject", "reversed-relation", "a", edge["origin"])
        control = notes.describe(graph, ["a","afeature"])["edges"][0]
        self.check_map("map-inject","direction mismatch",1,int(control["origin"]!=edge["origin"]))
        altered = deepcopy(graph)
        altered["aproof"]["links"] = [["참조한다", "afeature"]]
        path = observe(altered, "same-ids", 0)
        want = notes.describe(graph, wanted)["edges"]
        got = notes.describe(altered, path)["edges"]
        self.assertEqual(len(want),len(got))
        self.check_map("map-inject", ["wrong-verb",want,got], 1, sum(a!=b for a,b in zip(want,got)))

    def test_f_pl_28_ac8_map(self):
        self.check_path_policy()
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
        projects = {key: k.build(dict(m, id=key), {}, "map/", {}) for key in ("p","q")}
        self.check_route_controls(projects["p"][0], projects["q"][0])
        for project, (ns, files, state, _) in projects.items():
            self.check_map_controls(ns, files, state)
            self.check_map("map-path", [project, "color keys in route input"], [],
                           [key for n in ns.values() for key in n if "color" in key or "palette" in key])
            self.assertEqual(notes.route(ns, "bfeature", "d"), [])
            self.assertEqual(notes.route(ns, "d", "bproof"), [])
            for start, end in (("a","d"), ("d","a"), ("d","b"), ("b","d")):
                self.check_map("map-path", [project, "decision", start, end],
                               [start,end] if "a" in (start,end) else [], notes.route(ns,start,end))
            self.assertNotIn("d", {card["id"] for card in json.loads(files[state["maps"]["b"]])["nodes"]})
            for i in "ab":
                wanted = [i, i+"feature", i+"proof"]
                for chain in [wanted, wanted[::-1]]:
                    actual = notes.route(ns, chain[0], chain[-1])
                    self.check_map("map-path", project+"/"+chain[0], chain, actual)
                    edges = notes.describe(ns, actual)["edges"]
                    self.check_map("map-path", [project, chain[0], "directions"],
                                   [[i+"feature","구체화한다",i], [i+"proof","구현한다",i+"feature"]],
                                   sorted([e["origin"],e["relation"],e["target"]] for e in edges))
                self.assertEqual(notes.route(ns, i, ("b" if i == "a" else "a")+"proof"), [])
            self.assertTrue(all(n[0] == "소속" for n in notes.index(ns)["home"]))

    def test_f_pl_28_ac9_close(self):
        evidence.update(self, example, subject, tracked)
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
        evidence.restore(self, example, subject)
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
