import bpy,os,subprocess,sys,glob
B=r"C:\PATH\TO\slice"
py=glob.glob(os.path.join(sys.prefix,'bin','python.exe'))+glob.glob(os.path.join(os.path.dirname(bpy.app.binary_path),'*','python','bin','python.exe'))
print(py); subprocess.Popen([py[0],os.path.join(B,'pcsup.py'),bpy.app.binary_path,B],creationflags=0x08000000|0x00000200|0x00000008,close_fds=True,stdin=subprocess.DEVNULL,stdout=open(os.path.join(B,'sup_out.txt'),'w'),stderr=subprocess.STDOUT); print('render worker started')
