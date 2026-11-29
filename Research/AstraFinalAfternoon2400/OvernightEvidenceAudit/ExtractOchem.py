import re,io
t=io.open("OchemIndex.html",encoding="latin1").read()
hrefs=re.findall(r'href="([^"]+)"',t)
for h in hrefs: print(h)
print("---TEXT---")
plain=re.sub(r"<[^>]+>"," ",t); plain=re.sub(r"\s+"," ",plain)
print(plain)
