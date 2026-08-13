from __future__ import annotations

import os
import subprocess
import sys
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

import cv2
import numpy as np
import supervision as sv
from PIL import Image, ImageTk
import customtkinter as ctk

import database
import settings_manager
from ai_detector import AIDetector
from config import CAMERAS, DEFAULT_CAMERA, EXPORT_DIR, SNAPSHOT_DIR, VIDEO_SOURCE
from logic_engine import CampusGateLogic

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class CCTVGuiApp(ctk.CTk):
    """Advanced Embedded Multi-Camera Desktop Station for AI Campus CCTV Monitoring & Threat Intelligence."""

    def __init__(self) -> None:
        super().__init__()
        self.title("AI Campus Gate CCTV Station - Security Command Center")
        self.geometry("1400x900")
        self.minsize(1200, 800)

        self.camera_id_var = ctk.StringVar(value=DEFAULT_CAMERA)
        self.source_var = ctk.StringVar(value="0" if isinstance(VIDEO_SOURCE, int) else str(VIDEO_SOURCE))
        self.source_type_var = ctk.StringVar(value="webcam")
        self.status_var = ctk.StringVar(value="System Ready")
        self.line_ratio_var = ctk.DoubleVar(value=50.0)
        self.conf_var = ctk.DoubleVar(value=25.0)
        self.audio_alerts_var = ctk.BooleanVar(value=True)

        self.running = False
        self.stop_requested = False
        self.thread = None
        self.detector = None
        self.gate_logic = None

        self.current_preview_img = None
        self.current_snapshot_img = None

        self._build_ui()
        self._apply_ttk_theme()
        self._update_clock()

    def _update_clock(self):
        import datetime
        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        if hasattr(self, 'clock_label'):
            self.clock_label.configure(text=now)
        self.after(1000, self._update_clock)

    def _apply_ttk_theme(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Treeview", 
                        background="#1E1E2E", 
                        foreground="#CDD6F4", 
                        fieldbackground="#1E1E2E", 
                        rowheight=28,
                        borderwidth=0,
                        font=("Segoe UI", 10))
        style.configure("Treeview.Heading", 
                        background="#313244", 
                        foreground="#89B4FA", 
                        font=("Segoe UI", 11, "bold"),
                        borderwidth=0)
        style.map("Treeview", background=[("selected", "#89B4FA")], foreground=[("selected", "#11111B")])

    def _build_ui(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # HEADER
        header_frame = ctk.CTkFrame(self, fg_color="#11111B", corner_radius=0)
        header_frame.grid(row=0, column=0, sticky="ew", ipadx=10, ipady=10)
        header_frame.grid_columnconfigure(1, weight=1)

        title = ctk.CTkLabel(header_frame, text="AI CAMPUS CCTV COMMAND CENTER", font=ctk.CTkFont(size=20, weight="bold"), text_color="#89B4FA")
        title.grid(row=0, column=0, sticky="w", padx=20)

        self.clock_label = ctk.CTkLabel(header_frame, text="--:--:--", font=ctk.CTkFont(size=14, weight="bold"), text_color="#A6E3A1")
        self.clock_label.grid(row=0, column=1, sticky="e", padx=20)

        lockdown_btn = ctk.CTkButton(header_frame, text="🚨 LOCKDOWN", command=self._trigger_lockdown, fg_color="#F38BA8", hover_color="#D20F39", text_color="#11111B", font=ctk.CTkFont(weight="bold"))
        lockdown_btn.grid(row=0, column=2, sticky="e", padx=10)

        settings_btn = ctk.CTkButton(header_frame, text="⚙️ Settings", command=self._open_settings_dialog, width=120)
        settings_btn.grid(row=0, column=3, sticky="e", padx=10)

        self.status_label = ctk.CTkLabel(header_frame, textvariable=self.status_var, font=ctk.CTkFont(size=14, weight="bold"), text_color="#A6E3A1")
        self.status_label.grid(row=0, column=4, sticky="e", padx=20)

        # MAIN CONTENT
        main_split = ctk.CTkFrame(self, fg_color="transparent")
        main_split.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
        main_split.grid_columnconfigure(0, weight=6)
        main_split.grid_columnconfigure(1, weight=4)
        main_split.grid_rowconfigure(0, weight=1)

        # LEFT COLUMN (Video & Controls)
        left_col = ctk.CTkFrame(main_split, fg_color="#1E1E2E", corner_radius=10)
        left_col.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        left_col.grid_rowconfigure(1, weight=1)
        left_col.grid_columnconfigure(0, weight=1)

        # CONTROLS
        controls = ctk.CTkFrame(left_col, fg_color="transparent")
        controls.grid(row=0, column=0, sticky="ew", padx=15, pady=15)
        
        # Row 1: Source
        r1 = ctk.CTkFrame(controls, fg_color="transparent")
        r1.pack(fill="x", pady=5)
        
        ctk.CTkLabel(r1, text="Channel:", width=70, anchor="w").pack(side="left")
        cam_combo = ctk.CTkOptionMenu(r1, variable=self.camera_id_var, values=list(CAMERAS.keys()), width=100)
        cam_combo.pack(side="left", padx=5)

        ctk.CTkLabel(r1, text="Mode:", width=50, anchor="e").pack(side="left", padx=(10, 5))
        source_combo = ctk.CTkOptionMenu(r1, variable=self.source_type_var, values=["webcam", "video file", "demo"], width=120)
        source_combo.pack(side="left", padx=5)

        ctk.CTkLabel(r1, text="Source:", width=60, anchor="e").pack(side="left", padx=(10, 5))
        source_entry = ctk.CTkEntry(r1, textvariable=self.source_var)
        source_entry.pack(side="left", fill="x", expand=True, padx=5)

        browse_btn = ctk.CTkButton(r1, text="Browse", command=self._browse_file, width=80)
        browse_btn.pack(side="left", padx=5)

        # Row 2: Sliders
        r2 = ctk.CTkFrame(controls, fg_color="transparent")
        r2.pack(fill="x", pady=5)

        ctk.CTkLabel(r2, text="Gate Ratio:", width=80, anchor="w").pack(side="left")
        line_slider = ctk.CTkSlider(r2, from_=10.0, to=90.0, variable=self.line_ratio_var, command=self._on_line_slider_change)
        line_slider.pack(side="left", fill="x", expand=True, padx=10)

        ctk.CTkLabel(r2, text="Conf %:", width=60, anchor="e").pack(side="left", padx=10)
        conf_slider = ctk.CTkSlider(r2, from_=10.0, to=90.0, variable=self.conf_var, command=self._on_conf_slider_change)
        conf_slider.pack(side="left", fill="x", expand=True, padx=10)

        # Row 3: Buttons
        r3 = ctk.CTkFrame(controls, fg_color="transparent")
        r3.pack(fill="x", pady=(10, 0))

        self.start_btn = ctk.CTkButton(r3, text="▶ START CHANNEL", command=self.start_stream, fg_color="#A6E3A1", hover_color="#87C082", text_color="#11111B", font=ctk.CTkFont(weight="bold"))
        self.start_btn.pack(side="left", padx=(0, 10))

        self.stop_btn = ctk.CTkButton(r3, text="⏹ STOP CHANNEL", command=self.stop_stream, fg_color="#F38BA8", hover_color="#D20F39", text_color="#11111B", font=ctk.CTkFont(weight="bold"), state="disabled")
        self.stop_btn.pack(side="left")

        # VIDEO CANVAS
        self.video_canvas = tk.Canvas(left_col, bg="#11111B", highlightthickness=0)
        self.video_canvas.grid(row=1, column=0, sticky="nsew", padx=15, pady=(0, 15))

        # RIGHT COLUMN (Stats, Logs, Preview)
        right_col = ctk.CTkFrame(main_split, fg_color="transparent")
        right_col.grid(row=0, column=1, sticky="nsew")
        right_col.grid_rowconfigure(1, weight=1)
        right_col.grid_columnconfigure(0, weight=1)

        # STATS
        stats_frame = ctk.CTkFrame(right_col, fg_color="#1E1E2E", corner_radius=10)
        stats_frame.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        stats_frame.grid_columnconfigure((0, 1, 2), weight=1)

        self.stat_in_lbl = ctk.CTkLabel(stats_frame, text="IN\n0", font=ctk.CTkFont(size=18, weight="bold"), text_color="#A6E3A1")
        self.stat_in_lbl.grid(row=0, column=0, pady=15)

        self.stat_out_lbl = ctk.CTkLabel(stats_frame, text="OUT\n0", font=ctk.CTkFont(size=18, weight="bold"), text_color="#F38BA8")
        self.stat_out_lbl.grid(row=0, column=1, pady=15)

        self.stat_threat_lbl = ctk.CTkLabel(stats_frame, text="THREATS\n0", font=ctk.CTkFont(size=18, weight="bold"), text_color="#F9E2AF")
        self.stat_threat_lbl.grid(row=0, column=2, pady=15)

        # LOGS
        logs_frame = ctk.CTkFrame(right_col, fg_color="#1E1E2E", corner_radius=10)
        logs_frame.grid(row=1, column=0, sticky="nsew", pady=(0, 10))
        
        ctk.CTkLabel(logs_frame, text="Recent Audit Logs", font=ctk.CTkFont(weight="bold")).pack(anchor="w", padx=15, pady=(10, 5))

        tree_frame = ctk.CTkFrame(logs_frame, fg_color="transparent")
        tree_frame.pack(fill="both", expand=True, padx=15, pady=(0, 15))

        columns = ("id", "cam", "time", "person", "class", "dir", "threat")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=10)
        self.tree.heading("id", text="ID")
        self.tree.heading("cam", text="Cam")
        self.tree.heading("time", text="Time")
        self.tree.heading("person", text="Person")
        self.tree.heading("class", text="Class")
        self.tree.heading("dir", text="Dir")
        self.tree.heading("threat", text="Threat")

        self.tree.column("id", width=40, anchor="center")
        self.tree.column("cam", width=50, anchor="center")
        self.tree.column("time", width=70, anchor="center")
        self.tree.column("person", width=100, anchor="center")
        self.tree.column("class", width=70, anchor="center")
        self.tree.column("dir", width=60, anchor="center")
        self.tree.column("threat", width=110, anchor="center")

        tree_scroll = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=tree_scroll.set)

        self.tree.pack(side="left", fill="both", expand=True)
        tree_scroll.pack(side="right", fill="y")
        self.tree.bind("<<TreeviewSelect>>", self._on_log_select)

        # PREVIEW
        preview_frame = ctk.CTkFrame(right_col, fg_color="#1E1E2E", corner_radius=10)
        preview_frame.grid(row=2, column=0, sticky="ew")

        ctk.CTkLabel(preview_frame, text="Log Snapshot", font=ctk.CTkFont(weight="bold")).pack(anchor="w", padx=15, pady=(10, 0))

        self.snapshot_label = ctk.CTkLabel(preview_frame, text="Select a log to view snapshot", text_color="#6C7086", height=120)
        self.snapshot_label.pack(fill="x", pady=5)

        action_row = ctk.CTkFrame(preview_frame, fg_color="transparent")
        action_row.pack(fill="x", padx=15, pady=(0, 15))

        export_btn = ctk.CTkButton(action_row, text="Export CSV", command=self._export_csv, fg_color="#89DCEB", text_color="#11111B")
        export_btn.pack(side="left", padx=(0, 10))

        folder_btn = ctk.CTkButton(action_row, text="Open Folder", command=self._open_snapshots_folder, fg_color="#585B70")
        folder_btn.pack(side="left")

        self.protocol("WM_DELETE_WINDOW", self.on_close)

    def _trigger_lockdown(self) -> None:
        if messagebox.askyesno("Confirm Lockdown", "TRIGGER EMERGENCY GATE LOCKDOWN SYSTEM?"):
            database.trigger_emergency_lockdown("DESKTOP OPERATOR LOCKDOWN")
            messagebox.showwarning("Lockdown Active", "EMERGENCY GATE LOCKDOWN TRIGGERED!")

    def _browse_file(self) -> None:
        path = filedialog.askopenfilename(
            title="Select Video File",
            filetypes=[("Video files", "*.mp4 *.avi *.mov *.mkv *.webm"), ("All files", "*.*")],
        )
        if path:
            self.source_type_var.set("video file")
            self.source_var.set(path)

    def _on_line_slider_change(self, val) -> None:
        if self.gate_logic:
            self.gate_logic.set_line_y_ratio(float(val) / 100.0)

    def _on_conf_slider_change(self, val) -> None:
        if self.detector:
            self.detector.conf_thresh = float(val) / 100.0

    def _open_settings_dialog(self) -> None:
        dlg = ctk.CTkToplevel(self)
        dlg.title("System Settings")
        dlg.geometry("500x500")
        dlg.attributes("-topmost", True)
        
        s = settings_manager.load_settings()

        tabs = ctk.CTkTabview(dlg)
        tabs.pack(fill="both", expand=True, padx=10, pady=10)
        
        gen_tab = tabs.add("General")
        watch_tab = tabs.add("Watchlist")
        ui_tab = tabs.add("Appearance")

        # Appearance
        f0 = ctk.CTkFrame(ui_tab, fg_color="transparent")
        f0.pack(fill="x", pady=10)
        ctk.CTkLabel(f0, text="UI Theme:").grid(row=0, column=0, sticky="w", pady=5)
        theme_cb = ctk.CTkOptionMenu(f0, values=["Dark", "Light", "System"], command=ctk.set_appearance_mode)
        theme_cb.set(ctk.get_appearance_mode())
        theme_cb.grid(row=0, column=1, sticky="e", pady=5)

        # General
        f1 = ctk.CTkFrame(gen_tab, fg_color="transparent")
        f1.pack(fill="x", pady=10)

        ctk.CTkLabel(f1, text="Audio Threat Alerts:").grid(row=0, column=0, sticky="w", pady=5)
        audio_switch = ctk.CTkSwitch(f1, text="", variable=self.audio_alerts_var)
        audio_switch.grid(row=0, column=1, sticky="e", pady=5)

        ctk.CTkLabel(f1, text="Default Confidence (%):").grid(row=1, column=0, sticky="w", pady=5)
        conf_ent = ctk.CTkEntry(f1)
        conf_ent.insert(0, str(int(s.get("conf_threshold", 0.25) * 100)))
        conf_ent.grid(row=1, column=1, sticky="e", pady=5)

        # Watchlist
        f2 = ctk.CTkFrame(watch_tab, fg_color="transparent")
        f2.pack(fill="x", pady=10)

        ctk.CTkLabel(f2, text="Plate Number:").grid(row=0, column=0, sticky="w", pady=5)
        plate_ent = ctk.CTkEntry(f2)
        plate_ent.grid(row=0, column=1, sticky="e", pady=5)

        ctk.CTkLabel(f2, text="Status:").grid(row=1, column=0, sticky="w", pady=5)
        status_cb = ctk.CTkOptionMenu(f2, values=["BLACKLIST", "VIP"])
        status_cb.set("BLACKLIST")
        status_cb.grid(row=1, column=1, sticky="e", pady=5)

        def save_dlg():
            try:
                c_val = float(conf_ent.get()) / 100.0
                settings_manager.save_settings({"conf_threshold": c_val})
                p_val = plate_ent.get().strip()
                if p_val:
                    database.add_watchlist_entry(p_val, status_cb.get(), "Desktop User")
                if self.gate_logic:
                    self.gate_logic.reload_settings()
                dlg.destroy()
            except ValueError:
                pass

        save_b = ctk.CTkButton(dlg, text="Save Settings", command=save_dlg, fg_color="#A6E3A1", text_color="#11111B")
        save_b.pack(pady=10)

    def _parse_source(self):
        source_type = str(self.source_type_var.get()).strip().lower()
        val = str(self.source_var.get()).strip()

        if source_type == "demo":
            return "DEMO"
        if source_type == "webcam":
            return int(val) if val.isdigit() else 0
        return val or "data/test.mp4"

    def start_stream(self) -> None:
        if self.running:
            return

        database.init_db()
        self.running = True
        self.stop_requested = False
        self.status_var.set("Channel Active")
        self.status_label.configure(text_color="#A6E3A1")
        self.start_btn.configure(state="disabled")
        self.stop_btn.configure(state="normal")

        self.thread = threading.Thread(target=self._run_stream, daemon=True)
        self.thread.start()

    def stop_stream(self) -> None:
        self.stop_requested = True
        self.status_var.set("Stopping...")
        self.status_label.configure(text_color="#F38BA8")

    def _play_alert_sound(self):
        if self.audio_alerts_var.get():
            if sys.platform == "win32":
                import winsound
                threading.Thread(target=lambda: winsound.Beep(1000, 500), daemon=True).start()
            else:
                print("\a", end="", flush=True)

    def _run_stream(self) -> None:
        cam_id = str(self.camera_id_var.get()).strip()
        source = self._parse_source()

        self.detector = AIDetector(conf_thresh=float(self.conf_var.get()) / 100.0)
        self.gate_logic = CampusGateLogic(camera_id=cam_id)
        self.gate_logic.set_line_y_ratio(float(self.line_ratio_var.get()) / 100.0)

        demo_mode = (source == "DEMO")
        cap = None if demo_mode else cv2.VideoCapture(source)

        if not demo_mode and (cap is None or not cap.isOpened()):
            def show_err():
                self.status_var.set("Channel Error")
                self.status_label.configure(text_color="#F38BA8")
                self.running = False
                self.start_btn.configure(state="normal")
                self.stop_btn.configure(state="disabled")
                messagebox.showerror("Camera Error", f"Unable to open channel source: {source}")
            self.after(0, show_err)
            return

        demo_frame_num = 0

        try:
            while not self.stop_requested:
                if demo_mode:
                    frame, y1, y2 = self._generate_demo_frame(demo_frame_num)
                    demo_frame_num += 1
                else:
                    ret, frame = cap.read()
                    if not ret or frame is None or frame.size == 0:
                        self.after(0, lambda: self.status_var.set("Stream Ended"))
                        break

                detections = self.detector.process_frame(frame)
                if demo_mode and len(detections) == 0:
                    detections = sv.Detections(
                        xyxy=np.array([[180, y1, 240, y1 + 90], [400, y2, 500, y2 + 80]], dtype=np.float32),
                        confidence=np.array([0.88, 0.92], dtype=np.float32),
                        class_id=np.array([0, 2], dtype=np.int64),
                        tracker_id=np.array([1, 2], dtype=np.int64),
                    )

                events = self.gate_logic.update(detections, frame)

                for event in events:
                    threat_status = event.get("threat_status", "NORMAL")
                    if threat_status != "NORMAL":
                        self._play_alert_sound()

                    database.log_event(
                        track_id=event["track_id"],
                        object_type=event["class_name"],
                        direction=event["direction"],
                        frame=frame,
                        bbox=event["bbox"],
                        confidence=event["confidence"],
                        camera_id=cam_id,
                        person_code=event.get("person_code", "N/A"),
                        visit_count=event.get("visit_count", 1),
                        speed_kmh=event.get("speed_kmh", 0.0),
                        skin_ratio=event.get("skin_ratio", 100.0),
                        is_masked=event.get("is_masked", False),
                        threat_status=threat_status,
                        threat_category=event.get("threat_category", "NORMAL"),
                        severity_level=event.get("severity_level", "LOW"),
                        license_plate=event.get("license_plate", "N/A"),
                    )
                    self._update_logs_tree()

                annotated = self.gate_logic.draw_annotations(frame, detections)
                self._render_canvas_frame(annotated)
                self._update_stat_labels()

                cv2.waitKey(1)
        finally:
            if cap:
                cap.release()
            self.running = False
            def finish_ui():
                self.status_var.set("Ready")
                self.status_label.configure(text_color="#89B4FA")
                self.start_btn.configure(state="normal")
                self.stop_btn.configure(state="disabled")
            self.after(0, finish_ui)

    def _generate_demo_frame(self, frame_num: int):
        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        cycle = (frame_num // 120) % 2
        progress = (frame_num % 120) / 120.0

        if cycle == 0:
            y1 = int(80 + progress * 280)
            y2 = int(360 - progress * 280)
        else:
            y1 = int(360 - progress * 280)
            y2 = int(80 + progress * 280)

        cv2.rectangle(frame, (180, y1), (240, y1 + 90), (0, 255, 0), -1)
        cv2.putText(frame, "Person #1", (180, max(20, y1 - 8)), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 0), 1)

        cv2.rectangle(frame, (400, y2), (500, y2 + 80), (255, 150, 0), -1)
        cv2.putText(frame, "Car #2", (400, max(20, y2 - 8)), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 150, 0), 1)
        return frame, y1, y2

    def _render_canvas_frame(self, frame) -> None:
        try:
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            cw = max(320, self.video_canvas.winfo_width())
            ch = max(240, self.video_canvas.winfo_height())
            resized = cv2.resize(rgb, (cw, ch), interpolation=cv2.INTER_NEAREST)

            img = Image.fromarray(resized)
            self.current_preview_img = ImageTk.PhotoImage(image=img)
            self.after(0, lambda: self.video_canvas.create_image(0, 0, image=self.current_preview_img, anchor="nw"))
        except Exception:
            pass

    def _update_stat_labels(self) -> None:
        if self.gate_logic:
            counts = self.gate_logic.get_counts()
            stats = database.get_log_stats()
            def update():
                self.stat_in_lbl.configure(text=f"IN\n{counts['in_count']}")
                self.stat_out_lbl.configure(text=f"OUT\n{counts['out_count']}")
                self.stat_threat_lbl.configure(text=f"THREATS\n{stats['total_threats']}")
            self.after(0, update)

    def _update_logs_tree(self) -> None:
        try:
            logs = database.get_recent_logs(25)
            def update():
                for item in self.tree.get_children():
                    self.tree.delete(item)

                for log in logs:
                    time_str = log["timestamp"].split("T")[1][:8] if "T" in log["timestamp"] else log["timestamp"]
                    p_info = f"{log['person_code']}" if log["object_type"] == "person" else "N/A"
                    self.tree.insert(
                        "", "end",
                        values=(
                            log["id"], log["camera_id"].upper(), time_str, p_info,
                            log["object_type"], log["direction"], log["threat_status"]
                        )
                    )
            self.after(0, update)
        except Exception:
            pass

    def _on_log_select(self, event) -> None:
        selected = self.tree.selection()
        if not selected:
            return

        item = self.tree.item(selected[0])
        log_id = item["values"][0]

        try:
            logs = database.get_recent_logs(50)
            target_log = next((l for l in logs if l["id"] == log_id), None)

            if target_log:
                path = SNAPSHOT_DIR / target_log["snapshot_path"]
                if not path.exists():
                    path = SNAPSHOT_DIR / Path(target_log["snapshot_path"]).name

                if path.exists():
                    img = Image.open(path)
                    img.thumbnail((300, 200))
                    self.current_snapshot_img = ImageTk.PhotoImage(img)
                    info_txt = (
                        f"Log #{target_log['id']} [{target_log['camera_id'].upper()}]\n"
                        f"Person: {target_log['person_code']} (Visits: {target_log['visit_count']})\n"
                        f"Speed: {target_log.get('speed_kmh', 0.0)} km/h\n"
                        f"Threat: {target_log['threat_status']}\n"
                        f"Plate: {target_log['license_plate']}"
                    )
                    self.snapshot_label.configure(image=self.current_snapshot_img, text=info_txt, compound="top")
                else:
                    self.snapshot_label.configure(image="", text=f"Snapshot not found:\n{path.name}")
        except Exception as err:
            self.snapshot_label.configure(image="", text=f"Error loading snapshot: {err}")

    def _export_csv(self) -> None:
        try:
            path = database.export_to_csv()
            messagebox.showinfo("CSV Exported", f"Successfully exported audit log CSV to:\n{path}")
        except Exception as exc:
            messagebox.showerror("Export Failed", f"Error exporting CSV: {exc}")

    def _open_snapshots_folder(self) -> None:
        os.makedirs(SNAPSHOT_DIR, exist_ok=True)
        if sys.platform == "win32":
            os.startfile(str(SNAPSHOT_DIR))
        elif sys.platform == "darwin":
            subprocess.Popen(["open", str(SNAPSHOT_DIR)])
        else:
            subprocess.Popen(["xdg-open", str(SNAPSHOT_DIR)])

    def on_close(self) -> None:
        self.stop_requested = True
        self.destroy()

if __name__ == "__main__":
    app = CCTVGuiApp()
    app.mainloop()
