import os, tempfile
from pathlib import Path
os.environ["DATABASE_URL"]="sqlite:///"+str(Path(tempfile.mkdtemp())/"test.db").replace("\\","/")
os.environ["LLM_PROVIDER"]="demo"
