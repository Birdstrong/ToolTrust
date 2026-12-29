from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Study63'))
import model63
base=model63.describe
def reversed_prompt(t,names):return base(t,names[::-1])
if __name__=='__main__':
 model63.describe=reversed_prompt
 model63.run(Path(sys.argv[1]))
