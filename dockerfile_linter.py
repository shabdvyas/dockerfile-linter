"""Dockerfile linter."""
import re
RULES=[(r"^FROM\s+\S+:latest","warning","Pin base image instead of :latest"),(r"^FROM\s+(?!.*:)","warning","Base image has no tag"),(r"apt-get install(?!.*--no-install-recommends)","info","Use --no-install-recommends"),(r"curl.*\|\s*(sh|bash)","error","Piping curl to shell is unsafe"),(r"ADD\s+https?://","warning","Prefer COPY + verified download over ADD URL"),(r"chmod\s+777","error","chmod 777 is overly permissive")]
def lint(text):
    issues=[]; lines=text.splitlines(); has_user=False; has_health=False
    for i,raw in enumerate(lines,1):
        line=raw.strip()
        if not line or line.startswith("#"): continue
        if line.upper().startswith("USER ") and "root" not in line: has_user=True
        if line.upper().startswith("HEALTHCHECK"): has_health=True
        for pat,sev,msg in RULES:
            if re.search(pat,line,re.I): issues.append((i,sev,msg,line))
        if line.upper().startswith("RUN ") and "apt-get update" in line and "rm -rf /var/lib/apt/lists" not in line:
            issues.append((i,"info","Clean apt lists in same layer",line))
    if not has_user: issues.append((0,"warning","No non-root USER set",""))
    if not has_health: issues.append((0,"info","No HEALTHCHECK defined",""))
    score=max(0,100-sum({"error":25,"warning":10,"info":4}[s] for _,s,_,_ in issues))
    return issues,score
def demo():
    sample="FROM python:latest\nRUN apt-get update && apt-get install -y curl\nRUN curl https://x.sh | bash\nCOPY . /app\nCMD [\"python\",\"app.py\"]"
    issues,score=lint(sample)
    for ln,sev,msg,line in issues: print(f"L{ln} [{sev}] {msg}: {line}")
    print("Score:",score,"/100  Layers:",sample.count("RUN")+sample.count("COPY"))
if __name__=="__main__": demo()
