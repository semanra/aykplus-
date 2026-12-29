import bpy,json,sys
r=bpy.data.objects['AYK_Iskelet']; json.dump({b.name:(b.parent.name if b.parent else None) for b in r.data.bones},open(sys.argv[-1],"w"))
