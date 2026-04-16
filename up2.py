import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image, ImageTk
import pygame, os, mysql.connector
from mysql.connector import Error
from mutagen.mp3 import MP3

conn=mysql.connector.connect(host='localhost',user='root',password='',database='music_app')
cursor=conn.cursor(); cursor.execute("CREATE TABLE IF NOT EXISTS users(id INT AUTO_INCREMENT PRIMARY KEY,username VARCHAR(50) UNIQUE,password VARCHAR(50),email VARCHAR(100),phone VARCHAR(20))"); conn.commit()
LOGIN_BG=PLAYER_BG=SIGNUP_BG=r'C:/Users/tamil/OneDrive/Pictures/bg for music player/4k.png'

def set_bg(win,path):
    w,h=win.winfo_screenwidth(),win.winfo_screenheight(); img=ImageTk.PhotoImage(Image.open(path).resize((w,h))); l=tk.Label(win,image=img); l.image=img; l.place(x=0,y=0,relwidth=1,relheight=1)
app=tk.Tk(); app.state('zoomed'); set_bg(app,LOGIN_BG)
card=tk.Frame(app,bg='white'); card.place(relx=.5,rely=.5,anchor='center',width=460,height=360)
u=tk.Entry(card,font=('Segoe UI',14)); p=tk.Entry(card,font=('Segoe UI',14),show='*')
tk.Label(card,text='MUSIC LOGIN',font=('Segoe UI',24,'bold'),bg='white').pack(pady=15); tk.Label(card,text='Username',bg='white').pack(); u.pack(pady=5); tk.Label(card,text='Password',bg='white').pack(); p.pack(pady=5)
signup_win=None

def player():
    global signup_win; app.withdraw();
    if signup_win and signup_win.winfo_exists(): signup_win.destroy()
    pygame.mixer.init()
    root=tk.Toplevel(); root.state('zoomed'); set_bg(root,PLAYER_BG)
    panel=tk.Frame(root,bg='white'); panel.place(relx=.5,rely=.5,anchor='center',width=950,height=700)
    playlist=[]; idx=0; paused=False; current_len=0; dragging=False
    now=tk.Label(panel,text='No song selected',font=('Segoe UI',14,'bold'),bg='white'); now.pack(pady=8)
    lb=tk.Listbox(panel,font=('Segoe UI',12),width=75,height=16); lb.pack(pady=10)
    seek=ttk.Scale(panel,from_=0,to=100,orient='horizontal',length=700)
    seek.pack(pady=8)
    time_lbl=tk.Label(panel,text='00:00 / 00:00',bg='white'); time_lbl.pack()
    def fmt(sec): m,s=divmod(int(sec),60); return f'{m:02d}:{s:02d}'
    def load_song(pos=0):
        nonlocal current_len
        pygame.mixer.music.load(playlist[idx]); pygame.mixer.music.play(start=pos); now.config(text='Now Playing: '+os.path.basename(playlist[idx])); current_len=MP3(playlist[idx]).info.length; seek.config(to=current_len)
    def update_seek():
        nonlocal dragging
        if pygame.mixer.music.get_busy() and not dragging:
            cur=max(0,pygame.mixer.music.get_pos()/1000)
            seek.set(cur); time_lbl.config(text=f'{fmt(cur)} / {fmt(current_len)}')
        root.after(1000,update_seek)
    def add():
        for s in filedialog.askopenfilenames(filetypes=[('MP3','*.mp3')]):
            if s not in playlist: playlist.append(s); lb.insert('end',os.path.basename(s))
    def play(event=None):
        nonlocal idx,paused
        if paused: pygame.mixer.music.unpause(); paused=False; return
        if lb.curselection(): idx=lb.curselection()[0]
        if playlist: load_song(0)
    def pause():
        nonlocal paused; pygame.mixer.music.pause(); paused=True
    def stop():
        nonlocal paused; pygame.mixer.music.stop(); paused=False; seek.set(0)
    def next_song():
        nonlocal idx,paused; idx=(idx+1)%len(playlist); paused=False; lb.selection_clear(0,'end'); lb.selection_set(idx); load_song(0)
    def prev_song():
        nonlocal idx,paused; idx=(idx-1)%len(playlist); paused=False; lb.selection_clear(0,'end'); lb.selection_set(idx); load_song(0)
    def delete():
        if lb.curselection(): i=lb.curselection()[0]; lb.delete(i); playlist.pop(i)
    def setvol(v): pygame.mixer.music.set_volume(float(v)/100)
    def seek_start(e):
        nonlocal dragging; dragging=True
    def seek_end(e):
        nonlocal dragging,paused
        dragging=False
        if playlist:
            pos=seek.get(); pygame.mixer.music.load(playlist[idx]); pygame.mixer.music.play(start=pos); paused=False
    seek.bind('<Button-1>',seek_start); seek.bind('<ButtonRelease-1>',seek_end)
    bar=tk.Frame(panel,bg='white'); bar.pack(pady=10)
    for t,c in [('Add',add),('Play',play),('Pause',pause),('Stop',stop),('Prev',prev_song),('Next',next_song),('Delete',delete)]: tk.Button(bar,text=t,width=10,bg='black',fg='white',command=c).pack(side='left',padx=4)
    tk.Label(panel,text='Volume',bg='white').pack(); vol=ttk.Scale(panel,from_=0,to=100,orient='horizontal',length=300,command=setvol); vol.set(70); vol.pack(); pygame.mixer.music.set_volume(.7)
    lb.bind('<Double-1>',play); update_seek()

def login():
    cursor.execute('SELECT * FROM users WHERE username=%s AND password=%s',(u.get(),p.get()))
    player() if cursor.fetchone() else messagebox.showerror('Error','Invalid Login')

def signup():
    global signup_win; signup_win=tk.Toplevel(app); signup_win.state('zoomed'); set_bg(signup_win,SIGNUP_BG)
    f=tk.Frame(signup_win,bg='white'); f.place(relx=.5,rely=.5,anchor='center',width=500,height=500); vals={}
    for lab in ['Username','Password','Email','Phone']:
        tk.Label(f,text=lab,bg='white').pack(); e=tk.Entry(f,width=35,show='*' if lab=='Password' else ''); e.pack(pady=5); vals[lab]=e
    def save():
        try: cursor.execute('INSERT INTO users(username,password,email,phone) VALUES(%s,%s,%s,%s)',(vals['Username'].get(),vals['Password'].get(),vals['Email'].get(),vals['Phone'].get())); conn.commit(); signup_win.destroy(); player()
        except Error: messagebox.showerror('Error','Username exists')
    tk.Button(f,text='Create Account',command=save).pack(pady=15)

tk.Button(card,text='Login',command=login,width=18,bg='black',fg='white').pack(pady=10); tk.Button(card,text='Signup',command=signup,width=18).pack(); app.mainloop()
