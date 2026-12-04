
import tkinter as tk
from tkinter import ttk, messagebox
import serial
import serial.tools.list_ports
import threading
import queue

BAUD_RATE = 115200

REFERENCE = "ATGGTGCATCTGACTCCTGAGGAGAAGTCTGC"

SAMPLES = {
    0: REFERENCE,
    1: "ATGGTGAATCTGACTCCTGAGGAGAAGTCTGC",
    2: "ATGGTGAATCAGACACCTGAAGAGAAGACTGC",
    3: "ATGGTACATCTGCCTCCTGAGGAGAAGTCTGC"
}


class DNAAnalyzerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("FPGA DNA Analyzer")
        self.root.geometry("960x800")
        self.root.minsize(850, 700)
        self.root.configure(bg="#101827")

        self.ser = None
        self.running = False
        self.reader_thread = None
        self.rx_queue = queue.Queue()
        self.buffer = bytearray()

        self.bg = "#101827"
        self.panel = "#1B263B"
        self.accent = "#42D9E8"
        self.fg = "#EAF2F8"
        self.muted = "#A9B8CC"
        self.green = "#57E389"
        self.red = "#FF7676"

        self.build_ui()
        self.refresh_ports()
        self.root.after(100, self.process_queue)
        self.root.protocol("WM_DELETE_WINDOW", self.close_app)

    def build_ui(self):
        tk.Label(
            self.root,
            text="FPGA-BASED DNA SEQUENCE COMPARISON",
            font=("Segoe UI", 10),
            fg=self.muted, bg=self.bg
        ).pack(pady=(0, 12))

        connection = tk.Frame(
            self.root, bg=self.panel, padx=12, pady=12
        )
        connection.pack(fill="x", padx=20, pady=5)

        tk.Label(
            connection, text="COM PORT",
            fg=self.fg, bg=self.panel
        ).pack(side="left", padx=5)

        self.port_box = ttk.Combobox(
            connection, width=14, state="readonly"
        )
        self.port_box.pack(side="left", padx=5)

        tk.Button(
            connection, text="Refresh",
            command=self.refresh_ports
        ).pack(side="left", padx=4)

        self.connect_button = tk.Button(
            connection, text="Connect",
            command=self.toggle_connection,
            bg=self.accent, fg="#101827",
            font=("Segoe UI", 10, "bold"),
            relief="flat", padx=12
        )
        self.connect_button.pack(side="left", padx=5)

        self.status_label = tk.Label(
            connection, text="DISCONNECTED",
            fg=self.red, bg=self.panel,
            font=("Segoe UI", 10, "bold")
        )
        self.status_label.pack(side="right", padx=5)

        metrics = tk.Frame(self.root, bg=self.bg)
        metrics.pack(fill="x", padx=16, pady=10)

        self.match_label = self.metric(metrics, "MATCHES")
        self.mismatch_label = self.metric(metrics, "MISMATCHES")
        self.similarity_label = self.metric(metrics, "SIMILARITY")
        self.position_label = self.metric(metrics, "FIRST MISMATCH")

        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "DNA.Horizontal.TProgressbar",
            troughcolor=self.panel,
            background=self.accent,
            thickness=12
        )

        self.progress = ttk.Progressbar(
            self.root, maximum=100,
            style="DNA.Horizontal.TProgressbar"
        )
        self.progress.pack(fill="x", padx=25, pady=(0, 12))

        seq = tk.Frame(
            self.root, bg=self.panel, padx=14, pady=12
        )
        seq.pack(fill="x", padx=20, pady=5)

        tk.Label(
            seq, text="REFERENCE HBB SEQUENCE",
            fg=self.accent, bg=self.panel,
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="w")

        tk.Label(
            seq, text=REFERENCE,
            fg=self.fg, bg=self.panel,
            font=("Consolas", 12), wraplength=880
        ).pack(anchor="w", pady=(5, 12))

        tk.Label(
            seq, text="RECEIVED SAMPLE",
            fg=self.accent, bg=self.panel,
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="w")

        self.sample_label = tk.Label(
            seq, text="Waiting for FPGA data...",
            fg=self.fg, bg=self.panel,
            font=("Consolas", 12), wraplength=880
        )
        self.sample_label.pack(anchor="w", pady=(5, 0))

        variant = tk.Frame(
            self.root, bg=self.panel, padx=14, pady=12
        )
        variant.pack(fill="x", padx=20, pady=7)

        tk.Label(
            variant, text="HBB TARGET VARIANT SIGNATURES",
            fg=self.accent, bg=self.panel,
            font=("Segoe UI", 12, "bold")
        ).pack(anchor="w")

        self.hbs_label = tk.Label(
            variant, text="HbS signature: NOT CHECKED",
            fg=self.fg, bg=self.panel,
            font=("Segoe UI", 11)
        )
        self.hbs_label.pack(anchor="w", pady=(8, 3))

        self.hbc_label = tk.Label(
            variant, text="HbC signature: NOT CHECKED",
            fg=self.fg, bg=self.panel,
            font=("Segoe UI", 11)
        )
        self.hbc_label.pack(anchor="w", pady=3)

        self.summary_label = tk.Label(
            variant,
            text="Connect the FPGA and press BTNC to receive results.",
            fg=self.muted, bg=self.panel,
            font=("Segoe UI", 10, "bold"),
            wraplength=880, justify="left"
        )
        self.summary_label.pack(anchor="w", pady=(8, 2))

        tk.Label(
            self.root,
            text="Educational demonstration only — not a clinical diagnosis.",
            fg=self.muted, bg=self.bg,
            font=("Segoe UI", 9)
        ).pack(pady=4)

        log_frame = tk.Frame(
            self.root, bg=self.panel, padx=10, pady=8
        )
        log_frame.pack(
            fill="both", expand=True,
            padx=20, pady=(3, 14)
        )

        tk.Label(
            log_frame, text="UART COMMUNICATION LOG",
            fg=self.accent, bg=self.panel,
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="w")

        self.log_box = tk.Text(
            log_frame, height=5,
            bg="#0B1220", fg=self.fg,
            insertbackground=self.fg,
            font=("Consolas", 9),
            state="disabled", relief="flat"
        )
        self.log_box.pack(fill="both", expand=True, pady=(5, 0))

    def metric(self, parent, heading):
        frame = tk.Frame(
            parent, bg=self.panel, padx=5, pady=10
        )
        frame.pack(
            side="left", fill="both",
            expand=True, padx=4
        )

        tk.Label(
            frame, text=heading,
            fg=self.muted, bg=self.panel,
            font=("Segoe UI", 9, "bold")
        ).pack()

        label = tk.Label(
            frame, text="—",
            fg=self.accent, bg=self.panel,
            font=("Segoe UI", 18, "bold")
        )
        label.pack(pady=4)
        return label

    def refresh_ports(self):
        ports = [
            p.device for p in serial.tools.list_ports.comports()
        ]
        previous = self.port_box.get()
        self.port_box["values"] = ports

        if previous in ports:
            self.port_box.set(previous)
        elif ports:
            self.port_box.current(0)
        else:
            self.port_box.set("")

        self.log(
            "COM ports: " +
            (", ".join(ports) if ports else "none found")
        )

    def toggle_connection(self):
        if self.ser and self.ser.is_open:
            self.disconnect()
            return

        port = self.port_box.get()
        if not port:
            messagebox.showerror(
                "COM port", "Select the FPGA COM port first."
            )
            return

        try:
            self.ser = serial.Serial(
                port=port,
                baudrate=BAUD_RATE,
                bytesize=serial.EIGHTBITS,
                parity=serial.PARITY_NONE,
                stopbits=serial.STOPBITS_ONE,
                timeout=0.1
            )
        except (serial.SerialException, OSError) as exc:
            messagebox.showerror("Connection error", str(exc))
            return

        self.buffer.clear()
        self.running = True
        self.reader_thread = threading.Thread(
            target=self.serial_reader, daemon=True
        )
        self.reader_thread.start()

        self.status_label.config(
            text="CONNECTED", fg=self.green
        )
        self.connect_button.config(text="Disconnect")
        self.log("Connected to " + port)

    def disconnect(self):
        self.running = False
        ser = self.ser
        self.ser = None

        if ser:
            try:
                ser.close()
            except (serial.SerialException, OSError):
                pass

        self.status_label.config(
            text="DISCONNECTED", fg=self.red
        )
        self.connect_button.config(text="Connect")
        self.log("Disconnected")

    def serial_reader(self):
        while self.running:
            ser = self.ser
            if ser is None:
                break

            try:
                data = ser.read(64)
                if data:
                    self.buffer.extend(data)
                    self.parse_buffer()
            except (serial.SerialException, OSError) as exc:
                if self.running:
                    self.rx_queue.put(("error", str(exc)))
                break

    def parse_buffer(self):
        while True:
            try:
                start = self.buffer.index(0xAA)
            except ValueError:
                self.buffer.clear()
                return

            if start:
                del self.buffer[:start]

            if len(self.buffer) < 9:
                return

            packet = bytes(self.buffer[:9])

            if packet[8] != 0x55:
                del self.buffer[0]
                continue

            del self.buffer[:9]

            sample_id = packet[1]
            matches = packet[2]
            mismatches = packet[3]
            similarity = packet[4]
            mutation = packet[5]
            first_position = packet[6]
            variant_status = packet[7]

            if sample_id not in SAMPLES:
                self.rx_queue.put(("log", "Invalid sample ID"))
                continue

            if matches + mismatches != 32:
                self.rx_queue.put(("log", "Invalid base counts"))
                continue

            if similarity != (matches * 100) // 32:
                self.rx_queue.put(("log", "Invalid similarity"))
                continue

            if mutation not in (0, 1):
                continue

            if bool(mutation) != (mismatches > 0):
                continue

            if variant_status & 0xFC:
                self.rx_queue.put(("log", "Invalid variant flags"))
                continue

            result = {
                "sample_id": sample_id,
                "matches": matches,
                "mismatches": mismatches,
                "similarity": similarity,
                "mutation": mutation,
                "first_position": first_position,
                "hbs": bool(variant_status & 0x01),
                "hbc": bool(variant_status & 0x02)
            }

            self.rx_queue.put(("result", result))

    def process_queue(self):
        while True:
            try:
                kind, value = self.rx_queue.get_nowait()
            except queue.Empty:
                break

            if kind == "result":
                self.display_result(value)
            elif kind == "error":
                self.log("Serial error: " + value)
                self.disconnect()
            else:
                self.log(value)

        self.root.after(100, self.process_queue)

    def display_result(self, r):
        sample_id = r["sample_id"]

        self.match_label.config(text=str(r["matches"]))
        self.mismatch_label.config(text=str(r["mismatches"]))
        self.similarity_label.config(text=f'{r["similarity"]}%')
        self.progress["value"] = r["similarity"]

        self.position_label.config(
            text=str(r["first_position"] + 1)
            if r["mutation"] else "—"
        )

        self.sample_label.config(text=SAMPLES[sample_id])

        self.hbs_label.config(
            text="HbS signature: " +
            ("DETECTED" if r["hbs"] else "NOT DETECTED"),
            fg=self.red if r["hbs"] else self.fg
        )

        self.hbc_label.config(
            text="HbC signature: " +
            ("DETECTED" if r["hbc"] else "NOT DETECTED"),
            fg=self.red if r["hbc"] else self.fg
        )

        if r["hbs"] and r["hbc"]:
            summary = "Both target signatures detected."
        elif r["hbs"]:
            summary = "HbS target signature detected."
        elif r["hbc"]:
            summary = "HbC target signature detected."
        else:
            summary = "Neither target signature detected."

        self.summary_label.config(text=summary)

        self.log(
            f'Sample {sample_id} | '
            f'Matches {r["matches"]} | '
            f'Mismatches {r["mismatches"]} | '
            f'Similarity {r["similarity"]}% | '
            f'HbS {int(r["hbs"])} | HbC {int(r["hbc"])}'
        )

    def log(self, message):
        if not hasattr(self, "log_box"):
            return

        self.log_box.configure(state="normal")
        self.log_box.insert("end", message + "\n")
        self.log_box.see("end")
        self.log_box.configure(state="disabled")

    def close_app(self):
        self.disconnect()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = DNAAnalyzerGUI(root)
    root.mainloop()
