import bpy
def gpu_setup(hiprt=False):
    p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='HIP'
    try: p.refresh_devices()
    except Exception: p.get_devices()
    for d in p.devices: d.use=(d.type=='HIP')
    if hasattr(p,'use_hiprt'): p.use_hiprt=hiprt
    return [(d.name,d.type,d.use) for d in p.devices]
def hello(): beat(gpu_setup(), bpy.app.version_string)
