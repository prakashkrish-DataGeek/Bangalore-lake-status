import runpy,sys
sys.argv=['overture.py','transportation','segment','roads.gpkg'];src=open('overture.py').read().replace("f=(pc","f=pc.field('class').isin(['motorway','trunk','primary'])&(pc",1)
exec(src)
