# main.py  (application entry point and UI)
import os
import customtkinter as ctk
from PIL import Image
from tkinter import messagebox
import threading

# Core Logic Imports
from interview_manager import InterviewManager
from skill_gap import SkillGapAnalyzer
from career_service import CareerService
from gemini_service import ask_gemini_for_roadmap

COLOR_BG = "#0f172a"
COLOR_PRIMARY = "#1e3a8a"
COLOR_PRIMARY_HOVER = "#1e40af"
COLOR_ACCENT = "#3b82f6"
COLOR_TEXT = "#1e293b"
COLOR_MUTED = "#64748b"
COLOR_WHITE = "#ffffff"
COLOR_SUCCESS = "#10b981"
COLOR_WARNING = "#f59e0b"

ctk.set_appearance_mode("Light")


class CareerPlannerApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.interview = InterviewManager()

        self.title("AI Career Path Planner and Skill Gap Analyzer")
        self.geometry("1200x900")
        self.resizable(True, True)
        self.minsize(1000, 750)
        self.configure(fg_color=COLOR_BG)

        self.skills_loaded = False
        self.current_skill_values = {}
        self.total_skills = 5

        image_path = os.path.join("images", "career_planning.png")
        self.hero_image = None
        if os.path.exists(image_path):
            try:
                img = Image.open(image_path)
                self.hero_image = ctk.CTkImage(light_image=img, size=(550, 250))
            except Exception as e:
                print(f"Image load fallback: {e}")

        self.setup_ui()

    def setup_ui(self):
        # TOP HEADER
        self.header_frame = ctk.CTkFrame(self, fg_color=COLOR_PRIMARY, height=80, corner_radius=0)
        self.header_frame.pack(fill="x", side="top")
        self.header_frame.pack_propagate(False)

        header_content = ctk.CTkFrame(self.header_frame, fg_color="transparent")
        header_content.pack(fill="both", expand=True, padx=30)

        left_header = ctk.CTkFrame(header_content, fg_color="transparent")
        left_header.pack(side="left", fill="y")

        ctk.CTkLabel(left_header, text="AI Career Path Planner", font=("Segoe UI", 26, "bold"),
                     text_color=COLOR_WHITE).pack(anchor="w")
        ctk.CTkLabel(left_header, text="Skill Gap Analysis • Mock Interviews • Learning Roadmap", font=("Segoe UI", 13),
                     text_color=COLOR_WHITE).pack(anchor="w")

        self.status_label = ctk.CTkLabel(header_content, text="● Ready", font=("Segoe UI", 14), text_color=COLOR_WHITE)
        self.status_label.pack(side="right")

        # HERO BANNER
        if self.hero_image:
            self.banner_frame = ctk.CTkFrame(self, fg_color=COLOR_WHITE, height=200, corner_radius=15)
            self.banner_frame.pack(fill="x", padx=20, pady=(20, 10))
            self.banner_frame.pack_propagate(False)

            banner_content = ctk.CTkFrame(self.banner_frame, fg_color="transparent")
            banner_content.pack(fill="both", expand=True, padx=30, pady=15)

            ctk.CTkLabel(banner_content, image=self.hero_image, text="").pack(side="right", padx=10)

            text_container = ctk.CTkFrame(banner_content, fg_color="transparent")
            text_container.pack(side="left", fill="y")

            ctk.CTkLabel(text_container, text="Welcome to Your Career Assistant", font=("Segoe UI", 24, "bold"),
                         text_color=COLOR_TEXT).pack(anchor="w")
            ctk.CTkLabel(text_container, text="Assess skills, take mock interviews, and trigger customized AI maps.",
                         font=("Segoe UI", 14), text_color=COLOR_MUTED).pack(anchor="w", pady=(5, 10))

        # MAIN CONTAINER
        main_container = ctk.CTkFrame(self, fg_color="transparent")
        main_container.pack(fill="both", expand=True, padx=20, pady=10)

        # SIDEBAR
        self.sidebar = ctk.CTkFrame(main_container, width=220, fg_color=COLOR_WHITE, corner_radius=15)
        self.sidebar.pack(side="left", fill="y", padx=(0, 15))
        self.sidebar.pack_propagate(False)

        ctk.CTkLabel(self.sidebar, text="Assessment Overview", font=("Segoe UI", 16, "bold"),
                     text_color=COLOR_TEXT).pack(pady=(20, 15), padx=15, anchor="w")

        stats_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        stats_frame.pack(fill="x", padx=15, pady=10)

        self.stat_labels = {}
        for label, value in [("Skills Assessed", "0 / 5"), ("Average Score", "-"), ("Gap Analysis", "Pending")]:
            item = ctk.CTkFrame(stats_frame, fg_color="transparent")
            item.pack(fill="x", pady=5)
            ctk.CTkLabel(item, text=label, font=("Segoe UI", 12), text_color=COLOR_MUTED).pack(side="left")
            val_lbl = ctk.CTkLabel(item, text=value, font=("Segoe UI", 13, "bold"), text_color=COLOR_PRIMARY)
            val_lbl.pack(side="right")
            self.stat_labels[label] = val_lbl

        ctk.CTkButton(self.sidebar, text="Generate Report", font=("Segoe UI", 13, "bold"), fg_color=COLOR_PRIMARY,
                      hover_color=COLOR_PRIMARY_HOVER, height=40, corner_radius=10, command=self.generate_report).pack(
            pady=(20, 10), padx=15, fill="x")
        ctk.CTkButton(self.sidebar, text="Generate AI Roadmap", font=("Segoe UI", 13, "bold"), fg_color=COLOR_SUCCESS,
                      hover_color="#0e9f6e", height=40, corner_radius=10, command=self.trigger_ai_roadmap).pack(pady=5,
                                                                                                                padx=15,
                                                                                                                fill="x")
        ctk.CTkButton(self.sidebar, text="Reset", font=("Segoe UI", 13), fg_color="transparent", hover_color=COLOR_BG,
                      text_color=COLOR_PRIMARY, height=35, border_width=2, border_color=COLOR_PRIMARY, corner_radius=10,
                      command=self.reset_assessment).pack(pady=5, padx=15, fill="x")

        # TABS WORKSPACE
        content_frame = ctk.CTkFrame(main_container, fg_color="transparent")
        content_frame.pack(side="right", fill="both", expand=True)

        self.tabview = ctk.CTkTabview(content_frame, width=900, height=650, fg_color=COLOR_WHITE,
                                      segmented_button_fg_color=COLOR_BG, segmented_button_selected_color=COLOR_PRIMARY,
                                      corner_radius=15)
        self.tabview.pack(fill="both", expand=True)

        self.tab_audit = self.tabview.add("Skill Audit")
        self.tab_interview = self.tabview.add("Mock Interview")
        self.tab_roadmap = self.tabview.add("Learning Roadmap")

        self.setup_audit()
        self.setup_interview()
        self.setup_roadmap()

    def setup_audit(self):
        title_frame = ctk.CTkFrame(self.tab_audit, fg_color="transparent")
        title_frame.pack(fill="x", padx=25, pady=(20, 10))
        ctk.CTkLabel(title_frame, text="Skill Assessment Matrix", font=("Segoe UI", 22, "bold"),
                     text_color=COLOR_TEXT).pack(anchor="w")

        input_section = ctk.CTkFrame(self.tab_audit, fg_color="#f8fafc", corner_radius=12)
        input_section.pack(fill="x", padx=25, pady=15)

        input_row = ctk.CTkFrame(input_section, fg_color="transparent")
        input_row.pack(fill="x", padx=15, pady=15)

        # Locate this specific block in main.py -> setup_audit()
        self.career_var = ctk.StringVar(value="Select Career")
        self.career_select = ctk.CTkOptionMenu(
            input_row,
            values=[
                "Data Scientist",
                "Software Engineer",
                "Web Developer",
                "Mobile App Developer",
                "AI Engineer",
                "DevOps Engineer",
                "Cybersecurity Analyst",
                "Game Developer",
                "Embedded Systems Engineer"
            ],
            variable=self.career_var,
            width=250,
            height=45,
            fg_color=COLOR_WHITE,
            button_color=COLOR_PRIMARY,
            text_color=COLOR_TEXT
        )
        self.career_select.pack(side="left", padx=(0, 10))

        self.fetch_btn = ctk.CTkButton(input_row, text="Fetch Skills", font=("Segoe UI", 14, "bold"),
                                       fg_color=COLOR_PRIMARY, width=150, height=45, corner_radius=10,
                                       command=self.load_skills)
        self.fetch_btn.pack(side="left")

        self.skills_frame = ctk.CTkScrollableFrame(self.tab_audit, fg_color=COLOR_WHITE, border_width=2,
                                                   border_color="#e2e8f0", corner_radius=12)
        self.skills_frame.pack(fill="both", expand=True, padx=25, pady=15)

        self.placeholder_label = ctk.CTkLabel(self.skills_frame,
                                              text="Enter a target career track and click 'Fetch Skills' to initialize evaluation cards.",
                                              font=("Segoe UI", 14), text_color=COLOR_MUTED)
        self.placeholder_label.pack(expand=True, pady=40)

    def load_skills(self):
        for w in self.skills_frame.winfo_children():
            w.destroy()

        career = self.career_var.get()
        if career == "Select Career":
            messagebox.showwarning("Selection Missing", "Please select an explicit Career Track option first.")
            return

        skills = CareerService.get_skills(career)
        self.total_skills = len(skills)
        self.current_skill_values = {skill: 3 for skill in skills}

        # MODIFIED: Pass both skill values AND selected career title to the manager
        self.interview.set_skill_ratings(self.current_skill_values, career=career)

        for skill in skills:
            card = ctk.CTkFrame(self.skills_frame, fg_color=COLOR_WHITE, border_width=1, border_color="#e2e8f0",
                                corner_radius=10)
            card.pack(fill="x", pady=6, padx=10)

            lbl = ctk.CTkLabel(card, text=skill, font=("Segoe UI", 15, "bold"), text_color=COLOR_TEXT)
            lbl.pack(side="left", padx=15, pady=15)

            badge = ctk.CTkFrame(card, fg_color=COLOR_PRIMARY, width=40, height=30, corner_radius=6)
            badge.pack(side="right", padx=15)
            badge.pack_propagate(False)
            b_lbl = ctk.CTkLabel(badge, text="3", font=("Segoe UI", 13, "bold"), text_color=COLOR_WHITE)
            b_lbl.pack(expand=True)

            sld = ctk.CTkSlider(card, from_=1, to=5, width=250, number_of_steps=4, button_color=COLOR_PRIMARY,
                                progress_color=COLOR_ACCENT)
            sld.set(3)
            sld.pack(side="right", padx=10)

            def make_update_callback(b_lbl_obj, s_name):
                return lambda val: self.update_single_skill(s_name, int(val), b_lbl_obj)

            sld.configure(command=make_update_callback(b_lbl, skill))

        self.skills_loaded = True
        self.update_stats_ui()
        self.status_label.configure(text="● Skills Configured", text_color=COLOR_SUCCESS)

        # Update chat panel UI with custom field context immediately
        if hasattr(self, 'chat') and self.chat.winfo_exists():
            self.chat.delete("1.0", "end")
            self.chat.insert("end", "System Bot: ", "bot_name")
            self.chat.insert("end", f"Track updated to {career}. Let's run the diagnostic loops:\n\n", "bot_message")
            self.chat.insert("end", f"{self.interview.start()}\n\n", "bot_question")

    def update_single_skill(self, name, val, label_widget):
        label_widget.configure(text=str(val))
        self.current_skill_values[name] = val
        self.interview.set_skill_ratings(self.current_skill_values, career=self.career_var.get())
        self.update_stats_ui()

    def update_stats_ui(self):
        assessed = len(self.current_skill_values)
        self.stat_labels["Skills Assessed"].configure(text=f"{assessed} / {self.total_skills}")
        if assessed > 0:
            avg = sum(self.current_skill_values.values()) / assessed
            self.stat_labels["Average Score"].configure(text=f"{avg:.1f}/5")
            self.stat_labels["Gap Analysis"].configure(text="Evaluated", text_color=COLOR_SUCCESS)

    def setup_interview(self):
        header_frame = ctk.CTkFrame(self.tab_interview, fg_color="transparent")
        header_frame.pack(fill="x", padx=25, pady=(20, 10))
        ctk.CTkLabel(header_frame, text="Mock Technical Assessment", font=("Segoe UI", 22, "bold"),
                     text_color=COLOR_TEXT).pack(side="left")

        self.chat = ctk.CTkTextbox(self.tab_interview, font=("Segoe UI", 14), border_width=2, border_color="#e2e8f0",
                                   fg_color=COLOR_WHITE, text_color=COLOR_TEXT, corner_radius=12)
        self.chat.pack(fill="both", expand=True, padx=25, pady=10)

        # FIX: Avoid running self.interview.start() on empty state setup
        self.chat.insert("end", "System Bot: ", "bot_name")
        self.chat.insert("end", "Welcome! Please go to the 'Skill Audit' tab, select your desired career path, and click 'Fetch Skills' to initialize your custom field interview loop.\n\n", "bot_message")

        self.chat.tag_config("bot_name", foreground=COLOR_PRIMARY)
        self.chat.tag_config("bot_question", foreground=COLOR_ACCENT)
        self.chat.tag_config("bot_message", foreground=COLOR_TEXT)
        self.chat.tag_config("user_name", foreground=COLOR_PRIMARY_HOVER)

        input_frame = ctk.CTkFrame(self.tab_interview, fg_color="transparent")
        input_frame.pack(fill="x", padx=25, pady=(0, 20))

        self.entry = ctk.CTkEntry(input_frame, placeholder_text="Type technical answers here...", font=("Segoe UI", 14),
                                  height=50, border_color=COLOR_PRIMARY, corner_radius=10)
        self.entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.entry.bind("<Return>", lambda e: self.send_message())

        self.send_btn = ctk.CTkButton(input_frame, text="Send Answer", font=("Segoe UI", 14, "bold"),
                                      fg_color=COLOR_PRIMARY, width=120, height=50, corner_radius=10,
                                      command=self.send_message)
        self.send_btn.pack(side="right")

    def send_message(self):
        msg = self.entry.get().strip()
        if not msg:
            return

        self.chat.insert("end", "You: ", "user_name")
        self.chat.insert("end", f"{msg}\n\n", "bot_message")

        response = self.interview.submit_answer(msg)
        self.chat.insert("end", "System Bot: ", "bot_name")
        self.chat.insert("end", f"{response}\n\n", "bot_message")

        if self.interview.is_finished():
            self.entry.configure(state="disabled")
            self.send_btn.configure(state="disabled")

        self.chat.see("end")
        self.entry.delete(0, "end")

    def setup_roadmap(self):
        header_frame = ctk.CTkFrame(self.tab_roadmap, fg_color="transparent")
        header_frame.pack(fill="x", padx=25, pady=(20, 10))
        ctk.CTkLabel(header_frame, text="Dynamic Learning Roadmap", font=("Segoe UI", 22, "bold"),
                     text_color=COLOR_TEXT).pack(anchor="w")

        self.roadmap = ctk.CTkTextbox(self.tab_roadmap, font=("Segoe UI", 14), border_width=2, border_color="#e2e8f0",
                                      fg_color=COLOR_WHITE, text_color=COLOR_TEXT, corner_radius=12)
        self.roadmap.pack(fill="both", expand=True, padx=25, pady=15)

        self.roadmap.insert("end", "Waiting for Skill Input...\n\n", "header")
        self.roadmap.insert("end",
                            "Complete your skill assessment matrix on Tab 1, then hit 'Generate AI Roadmap' to fetch live structured resources from Gemini.\n",
                            "body")
        self.roadmap.tag_config("header", foreground=COLOR_PRIMARY)
        self.roadmap.tag_config("body", foreground=COLOR_TEXT)

    def trigger_ai_roadmap(self):
        if not self.current_skill_values:
            messagebox.showwarning("Missing Data", "Please fetch and rate your target skills before calling Gemini.")
            return

        self.status_label.configure(text="● Querying Gemini AI...", text_color=COLOR_WARNING)
        self.roadmap.delete("1.0", "end")
        self.roadmap.insert("end", "🤖 Activating Live Search Engines and Custom Synthesis. Please wait...\n")

        self.tabview.set("Learning Roadmap")

        def worker():
            full_report = self.interview.get_full_report()
            res_text = ask_gemini_for_roadmap(self.career_var.get(), full_report)
            self.after(0, lambda: self.display_roadmap(res_text))

        threading.Thread(target=worker, daemon=True).start()

    def display_roadmap(self, text):
        self.roadmap.delete("1.0", "end")

        # 1. Buang simbol Markdown yang menyakitkan mata
        clean_text = text
        clean_text = clean_text.replace("#### ", "")  # Buang heding h4
        clean_text = clean_text.replace("### ", "")  # Buang heading h3
        clean_text = clean_text.replace("## ", "")  # Buang heading h2
        clean_text = clean_text.replace("**", "")  # Buang bold stars

        # 2. Kemaskan susunan senarai (bullet points)
        # Menukar format pautan markdown [Nama](URL) kepada text biasa: Nama (URL)
        import re
        clean_text = re.sub(r'\[(.*?)\]\((.*?)\)', r'\1 (\2)', clean_text)

        # 3. Masukkan teks yang dah bersih ke dalam textbox
        self.roadmap.insert("end", clean_text)
        self.status_label.configure(text="● Roadmap Ready", text_color=COLOR_SUCCESS)

    def generate_report(self):
        if not self.current_skill_values:
            messagebox.showinfo("Empty Request", "Complete the profile skill matrix first.")
            return

        report_data = self.interview.get_skill_gap_report()
        slider_scores = self.current_skill_values
        interview_scores = self.interview.get_interview_derived_scores()

        # Reka bentuk teks laporan monospaced yang sangat tersusun & tally
        report = "=================================================================\n"
        report += "               EXECUTIVE SKILL ASSESSMENT REPORT                 \n"
        report += "=================================================================\n\n"
        report += f"🎯 Target Track Profile       : {self.career_var.get()}\n"
        report += f"📊 Overall Readiness Score    : {report_data['overall_score']:.1f}/100\n"
        report += f"🎓 Calculated Experience Tier : {report_data['readiness_level']}\n"
        report += f"⚠️ Primary Growth Gaps        : {', '.join(report_data['top_gaps']) if report_data['top_gaps'] else 'None'}\n\n"

        report += f"{'Skill Component':<22} | {'Slider':<6} | {'Iv Score':<8} | {'Final':<6} | {'Urgency'}\n"
        report += "-" * 65 + "\n"

        for skill, metrics in report_data["skill_breakdown"].items():
            # Dapatkan nilai asal untuk dipaparkan secara telus
            orig_slider = slider_scores.get(skill, 3)
            iv_val = f"{interview_scores[skill]:.1f}" if skill in interview_scores else "N/A"
            final_val = metrics['rating']

            report += f"{skill:<22} | {orig_slider:<6}/5 | {iv_val:<8} | {final_val:<6}/5 | {metrics['priority']}\n"

        report += "\n* Iv Score = Mock Interview Performance Evaluation Rating.\n"
        report += "* Final    = Balanced calibration between Self-Rating & Interview.\n"

        # Cipta tetingkap Custom Baru (Toplevel Window)
        report_win = ctk.CTkToplevel(self)
        report_win.title("Accurate System Analytics Summary")
        report_win.geometry("700x500")
        report_win.resizable(False, False)
        report_win.lift()
        report_win.attributes("-topmost", True)

        # Textbox berformat Monospaced
        report_text = ctk.CTkTextbox(
            report_win,
            font=("Consolas", 11),
            fg_color="#f8fafc",
            text_color="#1e293b",
            corner_radius=10
        )
        report_text.pack(fill="both", expand=True, padx=20, pady=(20, 15))
        report_text.insert("0.0", report)
        report_text.configure(state="disabled")

        # Butang Tutup
        ctk.CTkButton(
            report_win,
            text="Done",
            font=("Segoe UI", 13, "bold"),
            fg_color=COLOR_PRIMARY,
            hover_color=COLOR_PRIMARY_HOVER,
            width=120,
            command=report_win.destroy
        ).pack(pady=(0, 15))
        

    def reset_assessment(self):
        if messagebox.askyesno("Confirm Reset",
                               "Are you sure you want to scrub all custom scores and interview history?"):
            self.current_skill_values.clear()
            self.skills_loaded = False
            self.interview = InterviewManager()

            for w in self.skills_frame.winfo_children():
                w.destroy()

            self.placeholder_label = ctk.CTkLabel(self.skills_frame,
                                                  text="Enter a career target and click 'Fetch Skills' to see relevant skills.",
                                                  font=("Segoe UI", 14), text_color=COLOR_MUTED)
            self.placeholder_label.pack(expand=True, pady=40)

            self.stat_labels["Skills Assessed"].configure(text="0 / 5")
            self.stat_labels["Average Score"].configure(text="-")
            self.stat_labels["Gap Analysis"].configure(text="Pending", text_color=COLOR_TEXT)

            self.chat.delete("1.0", "end")
            self.setup_interview()
            self.entry.configure(state="normal")
            self.send_btn.configure(state="normal")

            self.roadmap.delete("1.0", "end")
            self.setup_roadmap()

            self.status_label.configure(text="● Ready", text_color=COLOR_WHITE)


if __name__ == "__main__":
    app = CareerPlannerApp()
    app.mainloop()