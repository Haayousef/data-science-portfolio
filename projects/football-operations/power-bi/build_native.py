"""Refresh report visuals and embedded model in the existing PBIP scaffold."""
import csv
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE / "native"
REPORT = ROOT / "FixtureLoad.Report" / "definition"
MODEL = ROOT / "FixtureLoad.SemanticModel"
TABLE = "Team Fixtures"
SCHEMAS = "https://developer.microsoft.com/json-schemas/fabric/"
FIELDS = (
    ("fixture_id","Fixture ID","int64","Int64.Type"),
    ("match_date","Match Date","dateTime","type date"),
    ("team","Club","string","type text"),
    ("opponent","Opponent","string","type text"),
    ("venue","Venue","string","type text"),
    ("goals_for","Goals For","int64","Int64.Type"),
    ("goals_against","Goals Against","int64","Int64.Type"),
    ("prior_date","Previous Match","dateTime","type date"),
    ("rest_days","Rest Days","int64","Int64.Type"),
    ("prior_14","Prior 14 Days","int64","Int64.Type"),
    ("points","Points","int64","Int64.Type"),
)
MEASURES = (
    ("Team Matches", "COUNTROWS('Team Fixtures')", "0"),
    ("Short Turnarounds", "COALESCE(COUNTROWS(FILTER('Team Fixtures', NOT ISBLANK('Team Fixtures'[Rest Days]) && 'Team Fixtures'[Rest Days] <= 3)), 0)", "0"),
    ("Short Turnaround Rate", "DIVIDE([Short Turnarounds], COUNTROWS(FILTER('Team Fixtures', NOT ISBLANK('Team Fixtures'[Rest Days]))))", "0.0%"),
    ("Points per Match", "DIVIDE(SUM('Team Fixtures'[Points]), [Team Matches])", "0.00"),
)


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def m_string(text):
    return '"' + text.replace('"', '""') + '"'


def build_model():
    model = MODEL / "definition"
    (model / "tables").mkdir(parents=True, exist_ok=True)
    write(MODEL / "definition.pbism", {"$schema": SCHEMAS+"item/semanticModel/definitionProperties/1.0.0/schema.json",
          "version":"4.2","settings":{"qnaEnabled":False}})
    (model / "database.tmdl").write_text("database\n\tcompatibilityLevel: 1600\n", encoding="utf-8")
    (model / "model.tmdl").write_text("model Model\n\tculture: en-GB\n\tdefaultPowerBIDataSourceVersion: powerBI_V3\n\tsourceQueryCulture: en-GB\n\nref table 'Team Fixtures'\n", encoding="utf-8")

    raw = (HERE.parent / "data" / "team_fixtures.csv").read_text(encoding="utf-8")
    rows = list(csv.DictReader(raw.splitlines()))
    assert len(rows)==112 and len({(r["fixture_id"],r["team"]) for r in rows})==112
    assert sum(bool(r["rest_days"]) and int(r["rest_days"]) <= 3 for r in rows)==24
    assert sum(bool(r["rest_days"]) for r in rows)==104
    text = ["table 'Team Fixtures'"]
    for _, name, dtype, _ in FIELDS:
        text += ["", f"\tcolumn '{name}'", f"\t\tdataType: {dtype}", "\t\tsummarizeBy: none", f"\t\tsourceColumn: {name}"]
        if dtype=="dateTime": text.append("\t\tformatString: dd MMM yyyy")
    for name, expr, mask in MEASURES:
        text += ["", f"\tmeasure '{name}' = {expr}", f"\t\tformatString: {mask}"]
    embedded = ",\n".join("\t"*5+m_string(line) for line in raw.splitlines())
    names = ",".join("{"+m_string(old)+","+m_string(new)+"}" for old,new,_,_ in FIELDS)
    types = ",".join("{"+m_string(new)+","+dtype+"}" for _,new,_,dtype in FIELDS)
    text += ["", "\tpartition 'Team Fixtures' = m", "\t\tmode: import", "\t\tsource =",
      "\t\t\tlet", "\t\t\t\tData = Text.Combine({",embedded,'\t\t\t\t}, "#(lf)"),',
      '\t\t\t\tRaw = Csv.Document(Text.ToBinary(Data), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),',
      "\t\t\t\tHeaders = Table.PromoteHeaders(Raw, [PromoteAllScalars=true]),",
      '\t\t\t\tBlankToNull = Table.ReplaceValue(Headers,"",null,Replacer.ReplaceValue,{"prior_date","rest_days"}),',
      f"\t\t\t\tRenamed = Table.RenameColumns(BlankToNull, {{{names}}}),",
      f'\t\t\t\tTyped = Table.TransformColumnTypes(Renamed, {{{types}}}, "en-GB")',
      "\t\t\tin", "\t\t\t\tTyped"]
    (model/"tables"/"Team Fixtures.tmdl").write_text("\n".join(text)+"\n",encoding="utf-8")


def projection(name, kind="Column", chart=False):
    item = {"field":{kind:{"Expression":{"SourceRef":{"Entity":TABLE}},"Property":name}},
            "queryRef":TABLE+"."+name,"nativeQueryRef":name}
    if chart: item["active"] = True
    return item


def literal(lit):
    return {"expr":{"Literal":{"Value":lit}}}


def title(text):
    return {"title":[{"properties":{"show":literal("true"),"text":literal("'"+text+"'")}}]}


def visual(page, key, kind, box, order, query=None, objects=None, chrome=None):
    name = hashlib.sha256(key.encode()).hexdigest()[:20]
    x,y,w,h=box
    body={"visualType":kind}
    if query: body["query"]={"queryState":{role:{"projections":p} for role,p in query.items()}}
    if objects: body["objects"]=objects
    if chrome: body["visualContainerObjects"]=chrome
    write(page/"visuals"/name/"visual.json",{
      "$schema":SCHEMAS+"item/report/definition/visualContainer/2.9.0/schema.json",
      "name":name,"position":{"x":x,"y":y,"width":w,"height":h,"z":order,"tabOrder":order},
      "visual":body})


def text_box(page, key, box, order, lines):
    vals=[{"textRuns":[{"value":v,"textStyle":{"fontSize":str(size)+"pt","color":c,
          **({"fontWeight":"bold"} if b else {})}}]} for v,size,c,b in lines]
    visual(page,key,"textbox",box,order,objects={"general":[{"properties":{"paragraphs":vals}}]})


def build_report():
    metadata=json.loads((REPORT/"pages"/"pages.json").read_text())
    page=REPORT/"pages"/metadata["activePageName"]
    p=json.loads((page/"page.json").read_text())
    p.update(displayName="Fixture Load",width=1280,height=720)
    write(page/"page.json",p)
    green="#087568"
    text_box(page,"headline",(24,14,1200,72),100,[
      ("Football Fixture Load",26,green,True),
      ("OPERATIONS ANALYTICS  /  SYNTHETIC LEAGUE  /  HASSAN YOUSEF",10,"#43576A",False)])
    slicer={"data":[{"properties":{"mode":literal("'Dropdown'")}}]}
    visual(page,"club","slicer",(24,92,275,84),200,{"Values":[projection("Club")]},slicer)
    visual(page,"venue","slicer",(312,92,240,84),300,{"Values":[projection("Venue")]},slicer)
    text_box(page,"howto",(574,98,658,68),350,[
      ("Start with club or venue. A short turnaround is three calendar days or fewer.",12,"#162C31",False)])
    visual(page,"kpis","cardVisual",(24,186,1232,112),400,
           {"Data":[projection(name,"Measure") for name,_,_ in MEASURES]})
    visual(page,"chart","clusteredBarChart",(24,318,484,338),500,
           {"Category":[projection("Club",chart=True)],"Y":[projection("Short Turnarounds","Measure")]},
           chrome=title("Short turnarounds by club"))
    visual(page,"fixtures","tableEx",(524,318,732,338),600,
           {"Values":[projection(name) for name in ["Match Date","Club","Opponent","Venue","Rest Days","Prior 14 Days","Points"]]},
           chrome=title("Match detail | rest days and preceding 14-day load"))
    text_box(page,"note",(24,666,1232,44),700,[
      ("Opening fixtures have no known rest interval. Simulated scores do not measure the impact of fatigue.",10,"#43576A",False)])


if __name__=="__main__":
    build_model()
    build_report()
