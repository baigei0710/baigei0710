"""Arch-inspired simulated boot sequence, integrated as GIF patches."""
SERVICES = [
    'Created slice System Slice.',
    'Listening on Journal Socket.',
    'Mounted Kernel Configuration File System.',
    'Started Journal Service.',
    'Loaded kernel modules.',
    'Started Device Event Manager.',
    'Found device /dev/nvme0n1p2.',
    'Finished File System Check on /dev/nvme0n1p2.',
    'Mounted /home.',
    'Reached target Local File Systems.',
    'Started D-Bus System Message Bus.',
    'Started User Login Management.',
    'Started Network Manager.',
    'Reached target Network.',
    'Started Network Time Synchronization.',
    'Started OpenSSH Daemon.',
    'Started Getty on tty1.',
    'Reached target Multi-User System.'
]
def show_boot(fp,base,indexed,encode,convert,line,matrix,user,bg,fg,muted,green,cyan,blue):
    from PIL import Image, ImageDraw
    screen=Image.new('RGB',base.size,bg)
    brush=ImageDraw.Draw(screen)
    line(brush,32,('Arch Linux',green,1),('  /  x86_64',fg),('  /  tty1',muted))
    line(brush,72,(':: ',cyan),('Loading Arch Linux kernel ...',fg))
    def send(y,ms):
        encode(fp,convert(screen.crop((0,y*2-27,screen.width,y*2+27))),0,y*2-27,ms)
    encode(fp,convert(screen),0,0,350)
    for i,(msg,ms) in enumerate([('Loading initial ramdisk ...',220),('Running early hook [udev]',160),('Triggering uevents ...',200),('Mounting real root ...',180)]):
        y=100+i*28
        line(brush,y,(':: ',cyan),(msg,fg))
        send(y,ms)
    line(brush,230,('Welcome to ',fg),('Arch Linux!',green,1))
    send(230,300)
    for i,msg in enumerate(SERVICES):
        y=274+28*i
        if i in (7,12):
            for k in range(3):
                brush.rectangle((0,y*2-27,screen.width,y*2+26),fill=bg)
                line(brush,y,('[ ',muted),(' '*k+'**'+' '*(2-k),green),(' ]  ',muted),('Checking file system ...' if i==7 else 'Starting Network Manager ...',muted))
                send(y,95 if k!=2 else 110)
            brush.rectangle((0,y*2-27,screen.width,y*2+26),fill=bg)
        line(brush,y,('[ ',muted),(' OK ',green,1),(' ]  ',muted),(msg,fg))
        send(y,600 if i==len(SERVICES)-1 else 100+i%4*30)
    # Full opaque frame clears all previous boot pixels, including the prompt.
    screen.paste(bg,(0,0,*screen.size))
    encode(fp,convert(screen),0,0,210)
