# run once from Blender: starts the render queue of this folder as a separate, hidden process
import bpy,os,subprocess,sys,glob
B=r"C:\Users\coavl\Videos\spacecut\cat"
py=next((p for p in (os.path.join(sys.prefix,'bin','python.exe'),os.path.join(sys.prefix,'python.exe')) if os.path.exists(p)),None) or glob.glob(os.path.join(sys.prefix,'**','python.exe'),recursive=True)[0]
subprocess.Popen([py,os.path.join(B,'sup.py'),bpy.app.binary_path,B],creationflags=0x08000000|0x00000200|0x00000008,stdin=subprocess.DEVNULL,stdout=open(os.path.join(B,'sup_out.txt'),'w'),stderr=subprocess.STDOUT,close_fds=True)
print('render queue started')
