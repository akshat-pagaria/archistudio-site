"""Offline tests for the blog bot (no network, no Claude): python3 seo/test_blog.py. Also run before every guide in CI."""
import datetime as dt
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import keywords as kw  # noqa: E402
import pipeline as gp  # noqa: E402


def ago(n):
    return (dt.date.today() - dt.timedelta(days=n)).isoformat()


def rows(*pairs):
    return [{"title": t, "url": u} for t, u in pairs]


def test_competition():
    q = "architecture case study sheet layout"
    weak = rows(("Case Studies in Software Architecture", "https://sei.cmu.edu/library/case-studies"),
                ("Phase 1 sheet", "https://x.edu/a.pdf"), ("Timber", "https://b.com/timber"), ("Fiverr", "https://fiverr.com/x"),
                ("Home", "https://c.com/"))
    strong = [{"title": "Architecture case study sheet layout", "url": f"https://www.archdaily.com/{i}/x"} for i in range(6)]
    assert kw.serp_competition(q, weak) < 20 < 90 < kw.serp_competition(q, strong)
    assert kw.serp_competition(q, weak[:3]) is None, "too few results must not read as easy"
    ours = [{"title": q, "url": "https://archistudioai.com/guides/x/"}] * 5
    assert kw.serp_competition(q, ours) is None


def test_parse():
    links = json.dumps([{"title": "A [1]", "url": "https://a.com/1"}, {"title": "A", "url": "https://a.com/1"}])
    stream = "\n".join(["not json", json.dumps({"type": "assistant", "message": {"content": [
        {"type": "tool_use", "id": "1", "name": "WebSearch", "input": {"query": "Sun Path"}}]}}),
        json.dumps({"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": "1",
                    "content": f'Web search results for query: "Sun Path"\n\nLinks: {links}\n\nmore'}]}})])
    assert kw.parse_searches(stream) == {"sun path": [{"title": "A [1]", "url": "https://a.com/1"}]}


def test_candidates():
    known = ["How to present site analysis"]
    assert kw.is_candidate("architecture bubble diagram examples", known)
    for bad in ("present site analysis", "software architecture case study", "architecture portfolio template free download",
                "sheet", "enterprise architecture diagram"):
        assert not kw.is_candidate(bad, known), bad


def test_backlog_refills_itself():
    topics = {"items": []}
    fake = lambda url, ua: json.dumps(["x", ["architecture zoning diagram symbols", "architecture model making tools"]]).encode()  # noqa: E731
    assert len(kw.discover(topics, [], fake, ago(0))) == 2

    def broken(url, ua):
        raise OSError("blocked")
    assert kw.discover(topics, [], broken, ago(0)) == []      # autocomplete down: not fatal
    search = lambda qs: {q: rows(*[("Other", f"https://{i}.com/{hash(q)}") for i in range(8)]) for q in qs}  # noqa: E731
    assert kw.check(topics, search, ago(0)) == 2 and len(kw.shortlist(topics)) == 2
    assert kw.check(topics, search, ago(0)) == 0               # already fresh


def test_overlap_and_shortlist():
    serp = [f"https://s{i}.com/a" for i in range(10)]
    other = [f"https://o{i}.com/a" for i in range(10)]
    t = {"items": [{"query": "done", "status": "done", "serp": serp},
                   {"query": "twin", "status": "pending", "competition": 5, "serp": serp},
                   {"query": "new", "status": "pending", "competition": 20, "serp": other},
                   {"query": "hard", "status": "pending", "competition": 80, "serp": other[:5] + serp[:5]}]}
    assert kw.drop_overlaps(t) == ["twin"]
    assert [x["query"] for x in kw.shortlist(t)] == ["new"], "a contested query must never be written"


def test_schedule():
    for days, due in ((0, False), (1, False), (2, True), (9, True)):
        assert gp.is_due({"items": [{"published": ago(days)}]}) is due
    assert gp.is_due({"items": []})
    # a year of nights, every fifth run failing: never two nights in a row, and still close to three a week
    day, last, posts, runs = dt.date(2027, 1, 4), None, [], 0
    for _ in range(364):
        if day.weekday() != 6 and (last is None or (day - last).days >= 2):
            runs += 1
            if runs % 5:
                last = day
                posts.append(day)
        day += dt.timedelta(days=1)
    assert len(posts) >= 2.4 * 52 and min((b - a).days for a, b in zip(posts, posts[1:])) >= 2, len(posts)


def test_plan_fallback():
    short = [{"query": f"architecture test {i}", "cluster": "boards", "competition": i, "serp": []} for i in range(4)]
    real = gp.claude
    try:
        gp.claude = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("down"))
        assert [c["query"] for c in gp.plan_new({"items": []}, [], short)] == [s["query"] for s in short[:3]]
        gp.claude = lambda *a, **k: json.dumps({"picks": [{"query": "made up"}, {"query": "architecture test 2", "group": "Boards",
                                               "slug": "t2"}], "reject": [{"query": "architecture test 0", "why": "no"}]})
        got = gp.plan_new({"items": []}, [], short)
        assert [c["query"][-1] for c in got] == ["2", "1", "3"] and got[0]["group"] == "Boards" and len(got[0]["related"]) >= 3
        assert short[0]["status"] == "skipped"
    finally:
        gp.claude = real


def test_asked_for_goes_first():
    items = [{"query": "b", "cluster": "x", "status": "pending", "next": 2}, {"query": "a", "cluster": "x", "status": "pending", "next": 1, "notes": "due 13 Jan"},
             {"query": "c", "cluster": "x", "status": "done", "next": 0.5}, {"query": "d", "cluster": "x", "status": "pending"}]
    assert [t["query"] for t in gp.asked_for({"items": items})] == ["a"]
    assert gp.asked_for({"items": items[2:]}) == []
    old, gp.claude = gp.claude, lambda *a, **k: (_ for _ in ()).throw(RuntimeError("offline"))
    try:
        got = gp.plan_new({"items": items}, [], gp.asked_for({"items": items}))
    finally:
        gp.claude = old
    assert got[0]["query"] == "a" and "due 13 Jan" in got[0]["angle"]


def test_review_needs_checked_facts():
    real, choice = gp.claude, {"slug": "x", "query": "q"}
    facts = [{"fact": str(i), "how": "https://a.com", "ok": True} for i in range(4)]
    try:
        for reply, passes in (({"pass": True, "checked": facts}, True), ({"pass": True, "checked": facts[:1]}, False),
                              ({"pass": True}, False), ({"pass": False, "problems": ["p"], "checked": facts}, False),
                              ({"pass": True, "checked": facts[:3] + [{**facts[3], "ok": False}]}, False)):
            gp.claude = lambda *a, r=reply, **k: json.dumps(r)
            assert (gp.review(choice) == []) is passes, reply
    finally:
        gp.claude = real


def test_table_labels():
    t = ('<table class="gtable"><thead><tr><th>Drawing</th><th>Size &amp; scale</th></tr></thead><tbody><tr><th scope="row">Plan</th>'
         "<td>1:100</td></tr></tbody></table>")
    out = gp.label_tables(t)
    assert '<td data-th="Size &amp; scale">1:100</td>' in out and gp.label_tables(out) == out


def test_quality_gate():
    assert gp.quality_checks("<h2>Scale</h2><p>Print the plan at 1:100 and check one door against a ruler.</p>") == []
    junk = "<p>In today's fast-paced world, it is important to note that we delve into the ever-evolving landscape.</p>" * 40
    assert gp.quality_checks(junk)



def test_portfolio_guides_link_to_their_own_tool():
    frag = '<p class="lede">x</p><h2>a</h2><p>{} costs {}.</p><section class="gfaq"><h3>Q?</h3><p>A.</p></section>'
    meta = {"title": "t", "seo_title": "t", "description": "d"}

    def cta(slug, link, price):
        probs = gp.draft_checks({"slug": slug, "query": "q", "mode": "new", "cluster": "c"}, meta, frag.format(link, price))
        return [x for x in probs if "call to action" in x or x.startswith("price")]
    board, book = gp.CTA_LINK[False], gp.CTA_LINK[True]
    assert not cta("school-portfolio-test", book, "$14.49") and not cta("a1-board-test", board, "$6.49")
    assert cta("school-portfolio-test", board, "$6.49") and cta("a1-board-test", book, "$14.49")
    assert cta("a1-board-test", board, "$12.99")


def test_topic_can_ask_for_more_links():
    links = "".join(f'<a href="https://a{i}.example/">x</a>' for i in range(5))
    real, gp.http_get = gp.http_get, lambda *a, **k: ""
    try:
        def over(**extra):
            choice = {"slug": "x", "query": "q", "mode": "new", "cluster": "c", **extra}
            probs = gp.draft_checks(choice, {"title": "t", "seo_title": "t", "description": "d"}, f'<p class="lede">{links}</p>')
            return any("external links" in p for p in probs)
        assert over() and over(max_links=4) and not over(max_links=5)
    finally:
        gp.http_get = real
    real, gp.claude = gp.claude, lambda *a, **k: '{"picks": [{"query": "many"}, {"query": "few"}]}'
    try:
        items = [{"query": q, "cluster": "c", "competition": 1, **e} for q, e in (("many", {"max_links": 12}), ("few", {}))]
        assert [c["max_links"] for c in gp.plan_new({"items": items}, [], items)] == [12, gp.MAX_LINKS]
    finally:
        gp.claude = real


if __name__ == "__main__":
    tests = [(n, f) for n, f in list(globals().items()) if n.startswith("test_")]
    for n, f in tests:
        f()
        print("ok", n)
    print(len(tests), "tests passed")
