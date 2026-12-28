import pyarrow.fs as fs,pyarrow.parquet as pq,pyarrow as pa,sys
from concurrent.futures import ThreadPoolExecutor
s=fs.S3FileSystem(anonymous=True,region='us-west-2',request_timeout=60)
th,ty,out,cols=sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4].split(',');B=[float(v) for v in sys.argv[5].split(':')]
fl=[f.path for f in s.get_file_info(fs.FileSelector(f'overturemaps-us-west-2/release/2026-12-16.0/theme={th}/type={ty}')) if f.path.endswith('.parquet')]
def one(p):
    f=pq.ParquetFile(s.open_input_file(p));m=f.metadata;ix={m.schema.column(i).path:i for i in range(m.num_columns)};g=[]
    for r in range(m.num_row_groups):
        q=m.row_group(r);st=lambda k:q.column(ix[k]).statistics
        if st('bbox.xmin').min<B[2] and st('bbox.xmax').max>B[0] and st('bbox.ymin').min<B[3] and st('bbox.ymax').max>B[1]:g.append(r)
    if not g:return None
    t=f.read_row_groups(g,columns=cols+['bbox']);d=t['bbox'].combine_chunks();import pyarrow.compute as pc
    k=lambda n:pc.struct_field(d,n);w=pc.and_(pc.and_(pc.less(k('xmin'),B[2]),pc.greater(k('xmax'),B[0])),pc.and_(pc.less(k('ymin'),B[3]),pc.greater(k('ymax'),B[1])));print(p[-60:],g,flush=True);return t.filter(w)
with ThreadPoolExecutor(24) as e:R=[r for r in e.map(one,fl) if r is not None]
t=pa.concat_tables(R);pq.write_table(t,out);print(out,t.num_rows,len(fl))
