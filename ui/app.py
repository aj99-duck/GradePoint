"""CustomTkinter desktop interface for GradePoint."""
from tkinter import filedialog, messagebox
import math
import customtkinter as ctk
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from core.calculations import calculate_sgpa, calculate_cgpa, percentage_from_cgpa, find_backlogs
from core.validation import validate_subject
from core.export import export_csv, export_pdf

BG = "#0B111B"
PANEL = "#121B28"
CARD = "#162231"
LINE = "#243247"
MUTED = "#92A1B5"
TEXT = "#F2F5FA"
ACCENT = "#72E0C2"
BLUE = "#7AA8FF"


class GradePointApp(ctk.CTk):
    def __init__(self, database):
        super().__init__()
        self.db = database
        self.title("GradePoint — Academic dashboard")
        self.geometry("1240x800")
        self.minsize(980, 650)
        self.configure(fg_color=BG)
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        self.scheme = self.db.get_grading_scheme()
        self.page = None
        self.nav_buttons = {}
        self._build_shell()
        self.show_page("Dashboard")

    def _build_shell(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self.sidebar = ctk.CTkFrame(self, width=228, corner_radius=0, fg_color="#0E1622", border_width=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(7, weight=1)
        brand = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        brand.pack(fill="x", padx=20, pady=(24, 28))
        ctk.CTkLabel(brand, text="G", width=38, height=38, corner_radius=12, fg_color=ACCENT, text_color="#07130F", font=ctk.CTkFont(size=20, weight="bold")).pack(side="left")
        ctk.CTkLabel(brand, text="GradePoint", font=ctk.CTkFont(size=19, weight="bold"), text_color=TEXT).pack(side="left", padx=11)
        ctk.CTkLabel(self.sidebar, text="WORKSPACE", text_color="#63748A", font=ctk.CTkFont(size=10, weight="bold")).pack(anchor="w", padx=22, pady=(0, 9))
        for label, icon in [("Dashboard", "⌂"), ("Semesters", "▤"), ("Backlogs", "◉"), ("Grading & Settings", "⚙")]:
            button = ctk.CTkButton(self.sidebar, text=f"{icon}    {label}", anchor="w", height=42, corner_radius=10,
                                   fg_color="transparent", hover_color="#1A2938", text_color=MUTED,
                                   font=ctk.CTkFont(size=13), command=lambda p=label: self.show_page(p))
            button.pack(fill="x", padx=12, pady=3)
            self.nav_buttons[label] = button
        self.sidebar_footer = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        self.sidebar_footer.pack(side="bottom", fill="x", padx=18, pady=19)
        ctk.CTkLabel(self.sidebar_footer, text="LOCAL & PRIVATE", text_color="#72839A", font=ctk.CTkFont(size=10, weight="bold")).pack(anchor="w")
        ctk.CTkLabel(self.sidebar_footer, text="Your records stay on this device", text_color="#63748A", font=ctk.CTkFont(size=10)).pack(anchor="w", pady=(5, 0))
        self.content = ctk.CTkFrame(self, fg_color=BG, corner_radius=0)
        self.content.grid(row=0, column=1, sticky="nsew")
        self.content.grid_columnconfigure(0, weight=1)
        self.content.grid_rowconfigure(1, weight=1)
        self.header = ctk.CTkFrame(self.content, fg_color=BG, height=76)
        self.header.grid(row=0, column=0, sticky="ew", padx=30, pady=(14, 0))
        self.header.grid_columnconfigure(0, weight=1)
        self.title_label = ctk.CTkLabel(self.header, text="", text_color=TEXT, font=ctk.CTkFont(size=25, weight="bold"))
        self.title_label.grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(self.header, text="●  OFFLINE MODE", text_color=ACCENT, font=ctk.CTkFont(size=10, weight="bold")).grid(row=0, column=1, padx=(8, 0), sticky="e")
        self.body = ctk.CTkScrollableFrame(self.content, fg_color=BG, corner_radius=0)
        self.body.grid(row=1, column=0, sticky="nsew", padx=30, pady=(0, 22))
        self.body.grid_columnconfigure(0, weight=1)

    def show_page(self, page):
        self.page = page
        titles = {"Dashboard": "Your academic overview", "Semesters": "Semester management", "Backlogs": "Backlog tracker", "Grading & Settings": "Grading & settings"}
        self.title_label.configure(text=titles[page])
        for label, button in self.nav_buttons.items():
            button.configure(fg_color="#1A2D3C" if page == label else "transparent", text_color=ACCENT if page == label else MUTED)
        for widget in self.body.winfo_children(): widget.destroy()
        if page == "Dashboard": self.render_dashboard()
        elif page == "Semesters": self.render_semesters()
        elif page == "Backlogs": self.render_backlogs()
        else: self.render_settings()

    def _card(self, parent, title, value, note, accent=ACCENT):
        frame = ctk.CTkFrame(parent, fg_color=CARD, corner_radius=15, border_width=1, border_color=LINE)
        ctk.CTkLabel(frame, text=title.upper(), text_color=MUTED, font=ctk.CTkFont(size=10, weight="bold")).pack(anchor="w", padx=17, pady=(15, 8))
        ctk.CTkLabel(frame, text=value, text_color=accent, font=ctk.CTkFont(size=27, weight="bold")).pack(anchor="w", padx=17)
        ctk.CTkLabel(frame, text=note, text_color="#718198", font=ctk.CTkFont(size=11)).pack(anchor="w", padx=17, pady=(5, 15))
        return frame

    def _summary(self):
        semesters = self.db.list_semesters()
        included = [s for s in semesters if s["subjects"]]
        if included:
            credits, weighted, cgpa = calculate_cgpa(included, self.scheme)
            latest_sgpa = calculate_sgpa(included[-1]["subjects"], self.scheme)[2]
            percentage = percentage_from_cgpa(cgpa, self.db.get_setting("multiplier", "9.5"))
        else: credits, weighted, cgpa, latest_sgpa, percentage = 0, 0, 0, 0, 0
        backlogs = find_backlogs(semesters)
        return semesters, included, credits, weighted, cgpa, latest_sgpa, percentage, backlogs

    def render_dashboard(self):
        s = self.db.get_setting("student_name", "Your name")
        semesters, included, credits, weighted, cgpa, latest, percentage, backlogs = self._summary()
        greeting = ctk.CTkFrame(self.body, fg_color=PANEL, corner_radius=16, border_width=1, border_color=LINE)
        greeting.grid(row=0, column=0, sticky="ew", pady=(0, 15))
        greeting.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(greeting, text=f"Welcome back, {s} 👋", text_color=TEXT, font=ctk.CTkFont(size=19, weight="bold")).grid(row=0,column=0,sticky="w",padx=20,pady=(17,4))
        ctk.CTkLabel(greeting, text=f"Your progress across {len(included)} semester{'s' if len(included)!=1 else ''}, all in one place.", text_color=MUTED, font=ctk.CTkFont(size=12)).grid(row=1,column=0,sticky="w",padx=20,pady=(0,17))
        cards = ctk.CTkFrame(self.body, fg_color="transparent")
        cards.grid(row=1, column=0, sticky="ew", pady=(0, 15))
        for i in range(4): cards.grid_columnconfigure(i, weight=1, uniform="cards")
        values = [("Latest SGPA",f"{latest:.2f}","Most recent semester",BLUE),("Overall CGPA",f"{cgpa:.2f}",f"{credits:g} credits · {weighted:.2f} weighted points",ACCENT),("Percentage",f"{percentage:.2f}%",f"CGPA × {float(self.db.get_setting('multiplier','9.5')):g}","#C6A3FF"),("Backlogs",str(len(backlogs)),"Subjects graded F","#FF9F9F")]
        for i,(title,value,note,color) in enumerate(values): self._card(cards,title,value,note,color).grid(row=0,column=i,sticky="ew",padx=(0 if i==0 else 8,0 if i==3 else 8))
        lower = ctk.CTkFrame(self.body, fg_color="transparent")
        lower.grid(row=2,column=0,sticky="nsew")
        lower.grid_columnconfigure(0,weight=3); lower.grid_columnconfigure(1,weight=2)
        chartcard = ctk.CTkFrame(lower,fg_color=PANEL,corner_radius=15,border_width=1,border_color=LINE)
        chartcard.grid(row=0,column=0,sticky="nsew",padx=(0,8))
        ctk.CTkLabel(chartcard,text="SGPA PERFORMANCE",text_color=TEXT,font=ctk.CTkFont(size=12,weight="bold")).pack(anchor="w",padx=18,pady=(16,2))
        ctk.CTkLabel(chartcard,text="Semester-by-semester progress",text_color=MUTED,font=ctk.CTkFont(size=11)).pack(anchor="w",padx=18)
        fig = Figure(figsize=(6.1,2.7),dpi=100,facecolor=PANEL)
        ax = fig.add_subplot(111); ax.set_facecolor(PANEL)
        if included:
            x = list(range(len(included))); scores = [calculate_sgpa(s["subjects"],self.scheme)[2] for s in included]
            ax.plot(x,scores,color="#72E0C2",linewidth=2.5,marker="o",markersize=7,markerfacecolor="#12241F",markeredgewidth=2)
            ax.set_xticks(x,[s["name"].replace("Semester ","Sem ") for s in included],color="#91A0B4",fontsize=8)
            ax.set_ylim(0,10); ax.set_yticks([0,2,4,6,8,10]); ax.tick_params(axis="y",colors="#718198",labelsize=8)
            ax.grid(axis="y",color="#253346",linewidth=.8); ax.spines[:].set_visible(False)
        else:
            ax.text(.5,.5,"Add a semester with subjects to see your progress",ha="center",va="center",color="#92A1B5",transform=ax.transAxes,fontsize=9)
            ax.set_axis_off()
        fig.tight_layout(pad=1.5)
        canvas = FigureCanvasTkAgg(fig,master=chartcard); canvas.draw(); canvas.get_tk_widget().pack(fill="both",expand=True,padx=7,pady=(0,8))
        recent = ctk.CTkFrame(lower,fg_color=PANEL,corner_radius=15,border_width=1,border_color=LINE)
        recent.grid(row=0,column=1,sticky="nsew",padx=(8,0))
        ctk.CTkLabel(recent,text="RECENT ACTIVITY",text_color=TEXT,font=ctk.CTkFont(size=12,weight="bold")).pack(anchor="w",padx=17,pady=(16,10))
        if not semesters: ctk.CTkLabel(recent,text="No semesters yet. Add your first semester to get started.",text_color=MUTED,wraplength=220,justify="left").pack(anchor="w",padx=17,pady=10)
        for sem in semesters[-4:][::-1]:
            row=ctk.CTkFrame(recent,fg_color="transparent"); row.pack(fill="x",padx=14,pady=6)
            sgpa_data=calculate_sgpa(sem["subjects"],self.scheme) if sem["subjects"] else None
            sgpa=sgpa_data[2] if sgpa_data else None
            ctk.CTkLabel(row,text="◈",text_color=ACCENT,font=ctk.CTkFont(size=17)).pack(side="left",padx=(0,9))
            block=ctk.CTkFrame(row,fg_color="transparent"); block.pack(side="left",fill="x",expand=True)
            ctk.CTkLabel(block,text=sem["name"],text_color=TEXT,font=ctk.CTkFont(size=12,weight="bold")).pack(anchor="w")
            ctk.CTkLabel(block,text=f"{sem['term'] or 'Semester record'} · {len(sem['subjects'])} subjects",text_color=MUTED,font=ctk.CTkFont(size=10)).pack(anchor="w")
            ctk.CTkLabel(row,text=f"{sgpa:.2f}" if sgpa is not None else "—",text_color=ACCENT,font=ctk.CTkFont(size=13,weight="bold")).pack(side="right")

    def render_semesters(self):
        top=ctk.CTkFrame(self.body,fg_color="transparent"); top.grid(row=0,column=0,sticky="ew",pady=(0,12)); top.grid_columnconfigure(0,weight=1)
        ctk.CTkLabel(top,text="Manage semesters and their subjects. Results recalculate as you make changes.",text_color=MUTED,font=ctk.CTkFont(size=12)).grid(row=0,column=0,sticky="w")
        ctk.CTkButton(top,text="＋  Add semester",height=36,corner_radius=10,fg_color=ACCENT,hover_color="#52C7A8",text_color="#06140F",font=ctk.CTkFont(size=12,weight="bold"),command=lambda:self.semester_dialog()).grid(row=0,column=1,sticky="e")
        semesters=self.db.list_semesters()
        if not semesters:
            empty=ctk.CTkFrame(self.body,fg_color=PANEL,corner_radius=15,border_width=1,border_color=LINE); empty.grid(row=1,column=0,sticky="ew",pady=20)
            ctk.CTkLabel(empty,text="Your semester list is ready",text_color=TEXT,font=ctk.CTkFont(size=17,weight="bold")).pack(pady=(28,7))
            ctk.CTkLabel(empty,text="Add a semester and start entering subjects to calculate your academic results.",text_color=MUTED).pack(pady=(0,24))
        for i,sem in enumerate(semesters,1):
            card=ctk.CTkFrame(self.body,fg_color=PANEL,corner_radius=15,border_width=1,border_color=LINE); card.grid(row=i,column=0,sticky="ew",pady=7); card.grid_columnconfigure(0,weight=1)
            detail=ctk.CTkFrame(card,fg_color="transparent"); detail.grid(row=0,column=0,sticky="w",padx=17,pady=(14,9))
            sgpa=calculate_sgpa(sem["subjects"],self.scheme)[2] if sem["subjects"] else None
            ctk.CTkLabel(detail,text=sem["name"],text_color=TEXT,font=ctk.CTkFont(size=16,weight="bold")).pack(side="left")
            meta = f"{sem['term']}  ·  {sgpa_data[0]:g} credits  ·  {sgpa_data[1]:.2f} weighted points" if sem["term"] and sgpa_data else (f"{sgpa_data[0]:g} credits  ·  {sgpa_data[1]:.2f} weighted points" if sgpa_data else sem["term"])
            ctk.CTkLabel(detail,text=f"  {meta}" if meta else "",text_color=MUTED,font=ctk.CTkFont(size=11)).pack(side="left")
            ctk.CTkLabel(card,text=f"SGPA  {sgpa:.2f}" if sgpa is not None else "SGPA  —",text_color=ACCENT,font=ctk.CTkFont(size=12,weight="bold")).grid(row=0,column=1,padx=(8,14),pady=(14,9))
            actions=ctk.CTkFrame(card,fg_color="transparent"); actions.grid(row=0,column=2,padx=(0,15),pady=(14,9))
            self._small_button(actions,"Edit",lambda x=sem:self.semester_dialog(x)).pack(side="left",padx=3)
            self._small_button(actions,"Delete",lambda x=sem:self.delete_semester(x),danger=True).pack(side="left",padx=3)
            ctk.CTkFrame(card,height=1,fg_color=LINE).grid(row=1,column=0,columnspan=3,sticky="ew")
            subjects=sem["subjects"]
            if subjects:
                hdr=ctk.CTkFrame(card,fg_color="transparent"); hdr.grid(row=2,column=0,columnspan=3,sticky="ew",padx=17,pady=(9,3)); hdr.grid_columnconfigure(0,weight=1)
                for col,label in [(0,"SUBJECT"),(1,"CREDITS"),(2,"GRADE"),(3,"POINTS"),(4,"ACTIONS")]:
                    if col==0: ctk.CTkLabel(hdr,text=label,text_color="#73849A",font=ctk.CTkFont(size=9,weight="bold")).grid(row=0,column=col,sticky="w")
                    else: ctk.CTkLabel(hdr,text=label,text_color="#73849A",font=ctk.CTkFont(size=9,weight="bold")).grid(row=0,column=col,padx=(22,0),sticky="e")
                for j,sub in enumerate(subjects,3):
                    line=ctk.CTkFrame(card,fg_color="transparent"); line.grid(row=j,column=0,columnspan=3,sticky="ew",padx=17,pady=4); line.grid_columnconfigure(0,weight=1)
                    ctk.CTkLabel(line,text=sub["name"],text_color=TEXT,font=ctk.CTkFont(size=12)).grid(row=0,column=0,sticky="w")
                    ctk.CTkLabel(line,text=f"{sub['credits']:g}",text_color=MUTED,width=55).grid(row=0,column=1,padx=(28,0))
                    ctk.CTkLabel(line,text=sub["grade"],text_color="#FF9F9F" if sub["grade"]=="F" else BLUE,width=55).grid(row=0,column=2,padx=(8,0))
                    ctk.CTkLabel(line,text=f"{self.scheme[sub['grade']]:g}",text_color=MUTED,width=55).grid(row=0,column=3,padx=(8,0))
                    self._small_button(line,"Edit",lambda x=sub,y=sem:self.subject_dialog(y,x)).grid(row=0,column=4,padx=(15,2))
                    self._small_button(line,"×",lambda x=sub:self.delete_subject(x),danger=True,width=30).grid(row=0,column=5,padx=(2,0))
            else: ctk.CTkLabel(card,text="No subjects yet",text_color=MUTED,font=ctk.CTkFont(size=11)).grid(row=2,column=0,columnspan=3,sticky="w",padx=17,pady=12)
            self._small_button(card,"＋  Add subject",accent=True,command=lambda x=sem:self.subject_dialog(x)).grid(row=999,column=0,columnspan=3,sticky="w",padx=14,pady=(8,13))

    def _small_button(self,parent,text,command=None,danger=False,accent=False,width=68):
        return ctk.CTkButton(parent,text=text,width=width,height=27,corner_radius=8,fg_color=ACCENT if accent else ("#3A2026" if danger else "#1D2A3B"),hover_color="#273A4F" if not accent and not danger else ("#5C2D36" if danger else "#52C7A8"),text_color="#06140F" if accent else ("#FFB0B6" if danger else "#BDCAD9"),font=ctk.CTkFont(size=10,weight="bold" if accent else "normal"),command=command)

    def semester_dialog(self, semester=None):
        self._form_dialog("Edit semester" if semester else "Add semester",[("Semester name",semester["name"] if semester else ""),("Term / academic year",semester["term"] if semester else "")],
                          lambda vals:self._save_semester(vals,semester))

    def _save_semester(self,vals,semester):
        name,term=vals
        if not name.strip(): raise ValueError("Semester name cannot be empty.")
        if semester:self.db.update_semester(semester["id"],name,term)
        else:self.db.add_semester(name,term)
        self.refresh()

    def subject_dialog(self,semester,subject=None):
        options=list(self.scheme)
        self._form_dialog("Edit subject" if subject else f"Add subject · {semester['name']}",
                          [("Subject name",subject["name"] if subject else ""),("Credits",str(subject["credits"]) if subject else "3"),("Letter grade",subject["grade"] if subject else "A")],
                          lambda vals:self._save_subject(vals,semester,subject),grade_options=options)

    def _save_subject(self,vals,semester,subject):
        name,credits,grade=validate_subject(*vals,self.scheme)
        if subject:self.db.update_subject(subject["id"],name,credits,grade)
        else:self.db.add_subject(semester["id"],name,credits,grade)
        self.refresh()

    def _form_dialog(self,title,fields,on_save,grade_options=None):
        win=ctk.CTkToplevel(self); win.title(title); win.geometry("410x350" if grade_options else "410x280"); win.resizable(False,False); win.configure(fg_color=BG); win.transient(self); win.grab_set()
        ctk.CTkLabel(win,text=title,text_color=TEXT,font=ctk.CTkFont(size=18,weight="bold")).pack(anchor="w",padx=24,pady=(22,15))
        entries=[]
        for i,(label,value) in enumerate(fields):
            ctk.CTkLabel(win,text=label,text_color=MUTED,font=ctk.CTkFont(size=11,weight="bold")).pack(anchor="w",padx=24,pady=(4,5))
            if label=="Letter grade" and grade_options:
                entry=ctk.CTkComboBox(win,values=grade_options,height=36,corner_radius=9); entry.set(value)
            else:
                entry=ctk.CTkEntry(win,height=36,corner_radius=9,placeholder_text=label); entry.insert(0,value)
            entry.pack(fill="x",padx=24,pady=(0,9)); entries.append(entry)
        def save():
            try:
                on_save([e.get() for e in entries]); win.destroy()
            except Exception as error: messagebox.showerror("Check your entry",str(error),parent=win)
        row=ctk.CTkFrame(win,fg_color="transparent"); row.pack(fill="x",padx=24,pady=(7,18))
        ctk.CTkButton(row,text="Cancel",fg_color="#202B3B",hover_color="#2C3C50",command=win.destroy).pack(side="right",padx=(8,0))
        ctk.CTkButton(row,text="Save",fg_color=ACCENT,hover_color="#52C7A8",text_color="#06140F",font=ctk.CTkFont(weight="bold"),command=save).pack(side="right")

    def delete_semester(self,semester):
        if messagebox.askyesno("Delete semester",f"Delete {semester['name']} and all its subjects?",parent=self):self.db.delete_semester(semester["id"]);self.refresh()
    def delete_subject(self,subject):
        if messagebox.askyesno("Delete subject",f"Delete {subject['name']}?",parent=self):self.db.delete_subject(subject["id"]);self.refresh()

    def render_backlogs(self):
        semesters=self.db.list_semesters(); backlogs=find_backlogs(semesters)
        top=ctk.CTkFrame(self.body,fg_color=PANEL,corner_radius=15,border_width=1,border_color=LINE); top.grid(row=0,column=0,sticky="ew",pady=(0,13)); top.grid_columnconfigure(1,weight=1)
        ctk.CTkLabel(top,text=str(len(backlogs)),text_color="#FF9F9F",font=ctk.CTkFont(size=32,weight="bold")).grid(row=0,column=0,rowspan=2,padx=20,pady=15)
        ctk.CTkLabel(top,text="Total backlogs",text_color=TEXT,font=ctk.CTkFont(size=14,weight="bold")).grid(row=0,column=1,sticky="sw",pady=(14,0))
        ctk.CTkLabel(top,text="Subjects graded F across all semesters",text_color=MUTED,font=ctk.CTkFont(size=11)).grid(row=1,column=1,sticky="nw",pady=(1,14))
        if not backlogs:
            card=ctk.CTkFrame(self.body,fg_color=PANEL,corner_radius=15,border_width=1,border_color=LINE);card.grid(row=1,column=0,sticky="ew",pady=7)
            ctk.CTkLabel(card,text="All clear",text_color=ACCENT,font=ctk.CTkFont(size=19,weight="bold")).pack(pady=(24,5));ctk.CTkLabel(card,text="No failed subjects found in your semester records.",text_color=MUTED).pack(pady=(0,24))
            return
        card=ctk.CTkFrame(self.body,fg_color=PANEL,corner_radius=15,border_width=1,border_color=LINE);card.grid(row=1,column=0,sticky="ew");card.grid_columnconfigure(0,weight=1)
        heads=[("SUBJECT",0), ("SEMESTER",1),("CREDITS",2),("GRADE",3)]
        for label,col in heads:ctk.CTkLabel(card,text=label,text_color="#73849A",font=ctk.CTkFont(size=9,weight="bold")).grid(row=0,column=col,sticky="w",padx=17,pady=13)
        for i,item in enumerate(backlogs,1):
            ctk.CTkLabel(card,text=item["name"],text_color=TEXT,font=ctk.CTkFont(size=12)).grid(row=i,column=0,sticky="w",padx=17,pady=12)
            ctk.CTkLabel(card,text=item["semester"],text_color=MUTED).grid(row=i,column=1,sticky="w",padx=17)
            ctk.CTkLabel(card,text=f"{item['credits']:g}",text_color=MUTED).grid(row=i,column=2,sticky="w",padx=17)
            ctk.CTkLabel(card,text="F",text_color="#FF9F9F",font=ctk.CTkFont(weight="bold")).grid(row=i,column=3,sticky="w",padx=17)

    def render_settings(self):
        name=self.db.get_setting("student_name","Your name")
        card=ctk.CTkFrame(self.body,fg_color=PANEL,corner_radius=15,border_width=1,border_color=LINE);card.grid(row=0,column=0,sticky="ew",pady=(0,13));card.grid_columnconfigure(0,weight=1)
        ctk.CTkLabel(card,text="STUDENT PROFILE",text_color=TEXT,font=ctk.CTkFont(size=13,weight="bold")).grid(row=0,column=0,sticky="w",padx=20,pady=(18,4))
        ctk.CTkLabel(card,text="Personalize your academic dashboard.",text_color=MUTED,font=ctk.CTkFont(size=11)).grid(row=1,column=0,sticky="w",padx=20)
        self.name_entry=ctk.CTkEntry(card,height=38,placeholder_text="Student name");self.name_entry.insert(0,name);self.name_entry.grid(row=2,column=0,sticky="ew",padx=20,pady=(13,12))
        ctk.CTkButton(card,text="Save name",width=105,height=32,fg_color="#20364A",hover_color="#2B4963",command=self.save_name).grid(row=2,column=1,padx=20,pady=(13,12))
        ctk.CTkFrame(self.body,height=1,fg_color="transparent").grid(row=1,column=0,pady=1)
        self.multiplier_entry=ctk.CTkEntry(card,height=38,placeholder_text="9.5")
        settings=ctk.CTkFrame(self.body,fg_color=PANEL,corner_radius=15,border_width=1,border_color=LINE);settings.grid(row=2,column=0,sticky="ew",pady=7);settings.grid_columnconfigure(0,weight=1)
        ctk.CTkLabel(settings,text="PERCENTAGE CONVERSION",text_color=TEXT,font=ctk.CTkFont(size=13,weight="bold")).grid(row=0,column=0,sticky="w",padx=20,pady=(18,4))
        ctk.CTkLabel(settings,text="Percentage = CGPA × multiplier. Use the factor specified by your university.",text_color=MUTED,font=ctk.CTkFont(size=11)).grid(row=1,column=0,columnspan=2,sticky="w",padx=20)
        self.multiplier_entry.insert(0,self.db.get_setting("multiplier","9.5"));self.multiplier_entry.grid(row=2,column=0,sticky="ew",padx=20,pady=13)
        ctk.CTkButton(settings,text="Save multiplier",height=34,fg_color="#20364A",hover_color="#2B4963",command=self.save_multiplier).grid(row=2,column=1,padx=20)
        gradecard=ctk.CTkFrame(self.body,fg_color=PANEL,corner_radius=15,border_width=1,border_color=LINE);gradecard.grid(row=3,column=0,sticky="ew",pady=7);gradecard.grid_columnconfigure(0,weight=1)
        ctk.CTkLabel(gradecard,text="GRADING SCHEME",text_color=TEXT,font=ctk.CTkFont(size=13,weight="bold")).grid(row=0,column=0,sticky="w",padx=20,pady=(18,4))
        ctk.CTkLabel(gradecard,text="Configure the grade labels and their point values for your institution.",text_color=MUTED,font=ctk.CTkFont(size=11)).grid(row=1,column=0,sticky="w",padx=20)
        self.grade_vars=[]
        grid=ctk.CTkFrame(gradecard,fg_color="transparent");grid.grid(row=2,column=0,columnspan=2,sticky="ew",padx=20,pady=12)
        for i,(grade,points) in enumerate(self.scheme.items()):
            cell=ctk.CTkFrame(grid,fg_color=CARD,corner_radius=9);cell.grid(row=i//4,column=i%4,sticky="ew",padx=4,pady=4);grid.grid_columnconfigure(i%4,weight=1)
            ctk.CTkLabel(cell,text=grade,text_color=ACCENT,font=ctk.CTkFont(size=12,weight="bold")).pack(side="left",padx=(10,4),pady=9)
            entry=ctk.CTkEntry(cell,width=52,height=27);entry.insert(0,f"{float(points):g}");entry.pack(side="right",padx=7,pady=7)
            self.grade_vars.append((grade,entry))
        ctk.CTkButton(gradecard,text="Save grading scheme",height=34,fg_color="#20364A",hover_color="#2B4963",command=self.save_scheme).grid(row=3,column=0,sticky="w",padx=20,pady=(0,16))
        note=ctk.CTkFrame(self.body,fg_color="#19251F",corner_radius=12,border_width=1,border_color="#2F5146");note.grid(row=4,column=0,sticky="ew",pady=10)
        ctk.CTkLabel(note,text="University formula",text_color=ACCENT,font=ctk.CTkFont(size=12,weight="bold")).pack(anchor="w",padx=16,pady=(12,3))
        ctk.CTkLabel(note,text="The default multiplier is 9.5. Confirm the official CGPA-to-percentage conversion with your university before using it for formal reporting.",text_color="#B5C6BF",wraplength=850,justify="left",font=ctk.CTkFont(size=11)).pack(anchor="w",padx=16,pady=(0,12))
        actions=ctk.CTkFrame(self.body,fg_color=PANEL,corner_radius=15,border_width=1,border_color=LINE);actions.grid(row=5,column=0,sticky="ew",pady=7)
        ctk.CTkLabel(actions,text="DATA & REPORTS",text_color=TEXT,font=ctk.CTkFont(size=13,weight="bold")).pack(anchor="w",padx=20,pady=(18,10))
        row=ctk.CTkFrame(actions,fg_color="transparent");row.pack(fill="x",padx=16,pady=(0,15))
        self._small_button(row,"Export CSV",self.export_csv,accent=True,width=100).pack(side="left",padx=4)
        self._small_button(row,"Academic PDF",self.export_pdf,width=110).pack(side="left",padx=4)
        self._small_button(row,"Load demo data",self.load_demo,width=120).pack(side="left",padx=4)
        self._small_button(row,"Reset all records",self.reset_data,danger=True,width=130).pack(side="right",padx=4)

    def save_name(self):
        value=self.name_entry.get().strip()
        if not value:messagebox.showerror("Name required","Student name cannot be empty.",parent=self);return
        self.db.set_setting("student_name",value);messagebox.showinfo("Saved","Student name updated.",parent=self)
    def save_multiplier(self):
        try:value=float(self.multiplier_entry.get())
        except ValueError:messagebox.showerror("Invalid multiplier","Enter a positive number.",parent=self);return
        if not math.isfinite(value) or value<=0:messagebox.showerror("Invalid multiplier","Multiplier must be a finite number greater than zero.",parent=self);return
        self.db.set_setting("multiplier",value);self.refresh();messagebox.showinfo("Saved","Percentage conversion updated.",parent=self)
    def save_scheme(self):
        try:
            scheme={grade:float(entry.get()) for grade,entry in self.grade_vars}
            if not scheme or any(not math.isfinite(v) or v<0 or v>10 for v in scheme.values()):raise ValueError("Grade points must be finite numbers between 0 and 10.")
            if "F" not in scheme or scheme["F"]!=0:raise ValueError("The F grade must remain in the scheme with 0 points for backlog tracking.")
            self.db.save_grading_scheme(scheme);self.scheme=scheme;self.refresh();messagebox.showinfo("Saved","Grading scheme updated.",parent=self)
        except ValueError as error:messagebox.showerror("Invalid grading scheme",str(error),parent=self)
    def export_csv(self):
        path=filedialog.asksaveasfilename(parent=self,defaultextension=".csv",filetypes=[("CSV file","*.csv")],initialfile="gradepoint-results.csv")
        if path:
            try:export_csv(path,self.db.get_setting("student_name","Your name"),self.db.list_semesters(),self.scheme,float(self.db.get_setting("multiplier","9.5")));messagebox.showinfo("Export complete",f"CSV report saved to:\n{path}",parent=self)
            except Exception as error:messagebox.showerror("Export failed",str(error),parent=self)
    def export_pdf(self):
        path=filedialog.asksaveasfilename(parent=self,defaultextension=".pdf",filetypes=[("PDF file","*.pdf")],initialfile="gradepoint-report.pdf")
        if path:
            try:export_pdf(path,self.db.get_setting("student_name","Your name"),self.db.list_semesters(),self.scheme,float(self.db.get_setting("multiplier","9.5")));messagebox.showinfo("Export complete",f"PDF report saved to:\n{path}",parent=self)
            except Exception as error:messagebox.showerror("Export failed",str(error),parent=self)
    def load_demo(self):
        if messagebox.askyesno("Load sample data","This replaces semester records with a sample student dataset. Continue?",parent=self):
            self.db.load_demo();self.refresh();messagebox.showinfo("Sample data loaded","Three sample semesters have been added.",parent=self)
    def reset_data(self):
        if messagebox.askyesno("Reset all records","Permanently delete all semesters and subjects from this device?",icon="warning",parent=self):
            self.db.reset();self.refresh();messagebox.showinfo("Records deleted","All semester and subject records were deleted.",parent=self)
    def refresh(self): self.show_page(self.page)
