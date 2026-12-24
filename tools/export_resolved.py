import sys,json,hashlib
from pathlib import Path
from calibrate_balance_v02 import apply,load_data,IDS
def main():
 base=load_data(Path(sys.argv[1]));profile=Path(sys.argv[2]);cfg=json.loads(profile.read_text());assert base['source_sha256']==cfg['base_source_sha256']
 d=apply(base,cfg)
 result={'schema_version':'0.2-resolved','status':'research_candidate_not_approved','source_sha256':base['source_sha256'],'profile_sha256':hashlib.sha256(profile.read_bytes()).hexdigest(),'usage':'Fully resolved coefficients. DO NOT apply overlay again. Level growth applied in combat exactly once. Other combat data from source unchanged.','basic': [d['basic_map'][b] for b in IDS],'active':[d['active_map'][b] for b in IDS],'support':[d['support_map'][b] for b in IDS]}
 Path(sys.argv[3]).write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':main()
