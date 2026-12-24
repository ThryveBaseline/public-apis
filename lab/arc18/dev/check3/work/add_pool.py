"""build_pool18.candidates, the file checked before (work/arc18) beside the file as it now stands (work/add_code/arc18, a
copy of after/arc18), one line at a time, then two answers with repeated items. usage: add_pool.py <audit folder>"""
import sys, os, importlib.util
sys.dont_write_bytecode = True
B = sys.argv[1]; W = os.path.join(B, "work", "add_tmp"); os.makedirs(W, exist_ok=True)
def load(tag, path):
    s = importlib.util.spec_from_file_location(tag, path); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
OLD = load("old_pool", os.path.join(B, "work", "arc18", "build_pool18.py")); NEW = load("new_pool", os.path.join(B, "work", "add_code", "arc18", "build_pool18.py"))
def what(mod, lines, width):
    p = os.path.join(W, "answer.txt"); open(p, "w", encoding="utf-8").write("\n".join(lines) + "\n"); got, passed = mod.candidates(p, width); os.remove(p); return got, passed
def one(mod, line, width):
    got, passed = what(mod, [line], width); return ("CANDIDATE " + ",".join(got[0])) if got else "passed over, printed" if passed else "passed over, silent"
SIX = ["plm,Grunfeld,firm,year,value+capital,inv", "1. plm,EmplUK,firm,year,wage+capital,emp", "1.plm,Males,nr,year,exper+school,wage", "2)plm,Wages,id,year,exp+wks,lwage", "-plm,Crime,county,year,prbarr+prbconv,crmrte",
       "*plm,Snmesp,firm,year,n+k,y", "\u2022Ecdat,Airline,airline,year,pf+lf,cost", "* plm,StarBullet,id,year,a+b,y", "(3) pder,Solow,country,year,a + b,y.", "- **plm,Grunfeld2,firm,year,value+capital,inv**",
       '"plm","Hedonic","townid","t","a+b","mv"', '1) "plm","QuotedNum","id","year","a+b","y".', "'plm','Single','id','year','a+b','y'", "`plm`, `Cigar`, `state`, `year`, `price + ndi`, `sales`",
       "**plm**, **LaborSupply**, **id**, **year**, **kids+age**, **lnhr**", '" plm "," Blank "," id "," year "," a+b "," y "', "plm , Spaces , id , year , a + b , y",
       "`plm`,`Produc`,`state`,`year`,`pcap`+`hwy`+`water`,`gsp`", 'plm,RiceFarms,id,time,"size"+"seed",goutput', "plm,TwoId,`state`+`county`,year,a+b,y",
       "plm,UnionWage,id.no,year,exp_yrs+school.yrs,log_wage", "pkg,Panel,id,year,1990_gdp+x2,y1", "pkg,Panel2,state+county,year,x1+x2,y", "pkg,Panel3,state + county,year,x1 + x2,y", "plm,Dotted,id,year,x.1+x.2,rate.",
       "plm,Star,id,year*,a+b,y*", "plm,Prime,id,year,a+b,y'", "\u201cplm\u201d,\u201cCurly\u201d,\u201cid\u201d,\u201cyear\u201d,\u201ca+b\u201d,\u201cy\u201d", "\u2013 plm,EnDash,id,year,a+b,y", "\u2013plm,EnDash2,id,year,a+b,y",
       "**1.** plm,Bold,id,year,a+b,y", "`1.plm,Tick,id,year,a+b,y`", "1.5,2,3,4,5,6", "-,-,-,-,-,-", "'','','','','',''",
       "| plm | Wages | id | year | exp+wks | lwage |", "plm;Semi;id;year;a+b;y", "plm\tTab\tid\tyear\ta+b\ty", "plm,Crime,county,year,prbarr+prbconv,crmrte  # a comment", "plm,Trail,id,year,a+b,y,", 'plm,Grunfeld,"firm,year",t,a+b,inv',
       "Package: plm, Item: Grunfeld, subject: firm, order: year, inputs: value+capital, outcome: inv", "I would take the panel with inputs a+b.", "No candidate here",
       "Package,Item,subject column(s),order column,input columns joined with +,outcome column", "**Package**,**Item**,**subject**,**order**,**inputs**,**outcome**", "somepkg,SomePanel,firm,year,price+income,sales", '"somepkg","SomePanel","firm","year","price+income","sales"']
FIVE = ["nlme,Orthodont,Subject,age,distance", '"nlme","Orthodont","Subject","age","distance"', "3.nlme,Orthodont,Subject,age,distance", "| nlme | Orthodont | Subject | age | distance |", "nlme;Orthodont;Subject;age;distance",
        "nlme,Orthodont,Subject+Sex,age,distance", "nlme,Orthodont,Subject,age,distance (my first choice)", "`somepkg`,`SomeData`,`id`,`x`,`y`"]
for width, lines in ((6, SIX), (5, FIVE)):
    print(f"\nlines of {width} fields, each alone in an answer (= the same before and now; > changed)")
    for t in lines:
        a, b = one(OLD, t, width), one(NEW, t, width); print(f"   {'=' if a == b else '>'} {t!r}\n        " + (b if a == b else f"before: {a}\n        now:    {b}"))
print("\nan answer that names an item more than once (six fields)")
ans = ["plm,EmplUK,firm,year,wage+capital,emp", "plm,EMPLUK,firm,year,wage+output,emp", 'plm,"EmplUK",firm,year,emp+capital,wage', "AER,EmplUK,firm,year,wage+capital,emp"]
for name, mod in (("before", OLD), ("now", NEW)):
    got, passed = what(mod, ans, 6); print(f"   {name}: candidates {[','.join(c) for c in got]}; printed {passed}; in neither {[t for t in ans if t not in passed and not any(','.join(c) == t.replace(chr(34), '') for c in got)]}")
print("\nan answer of fourteen good lines"); got, passed = what(NEW, [f"plm,Item{k},id,year,a+b,y" for k in range(14)], 6); print(f"   now: {len(got)} candidates, {len(passed)} printed (the thirteenth and fourteenth are in neither)")
