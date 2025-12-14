from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.table import Table
from rich.align import Align
from rich.prompt import Prompt
import random
import time
import sys
import json
import os
import glob

console = Console()

def tampilkan_banner():
    title = Text("Group 16 CLI Project", style="bold cyan", justify="center")
    subtitle = Text("Created by: Akhyar, Jihan, Khansa", style="italic white", justify="center")
    
    welcome_text = """
███████╗██╗██╗  ██╗████████╗███████╗███████╗███╗   ██╗
██╔════╝██║╚██╗██╔╝╚══██╔══╝██╔════╝██╔════╝████╗  ██║
███████╗██║ ╚███╔╝    ██║   █████╗  █████╗  ██╔██╗ ██║
╚════██║██║ ██╔██╗    ██║   ██╔══╝  ██╔══╝  ██║╚██╗██║
███████║██║██╔╝ ██╗   ██║   ███████╗███████╗██║ ╚████║
╚══════╝╚═╝╚═╝  ╚═╝   ╚═╝   ╚══════╝╚══════╝╚═╝  ╚═══╝
    """
    console.print(Panel(Align.center(welcome_text + "\n" + str(title) + "\n" + str(subtitle)), border_style="green", title="Welcome"))
    console.print("© [link=https://coffee.xiastore.web.id]https://coffee.xiastore.web.id[/link]")

def load_scoreterbaik(nama_file):
    if not os.path.exists("best_score.json"):
        return None
    try:
        with open("best_score.json", "r") as f:
            data = json.load(f)
            return data.get(nama_file)
    except:
        return None

def simpan_scoreterbaik(nama_file, score, benar, total):
    data = {}
    if os.path.exists("best_score.json"):
        try:
            with open("best_score.json", "r") as f:
                data = json.load(f)
        except:
            pass
    
    current_best = data.get(nama_file)
    if current_best is None or score > current_best["score"] or (score == current_best["score"] and total > current_best["total"]):
        data[nama_file] = {
            "score": score,
            "benar": benar,
            "total": total
        }
        with open("best_score.json", "w") as f:
            json.dump(data, f)
        return True
    return False

def cari_file_soal():
    quiz_files = {}
    idx = 1
    for filepath in glob.glob("soal_*.txt"):
        filename = os.path.basename(filepath)
        display_name = filename.replace("soal_", "").replace(".txt", "").replace("_", " ").title()
        quiz_files[str(idx)] = {"display_name": display_name, "filename": filename}
        idx += 1
    return quiz_files

def ambil_soal(nama_file):
    soal_asli = []
    try:
        with open(nama_file, "r", encoding="utf-8") as file:
            for line in file:
                if "||" in line:
                    soal_asli.append(line.strip())
    except FileNotFoundError:
        console.print("[bold red]Error: File " + nama_file + " tidak ditemukan![/bold red]")
        sys.exit()
    return soal_asli

def buat_soal(soal_asli, jumlah_soal):
    random.shuffle(soal_asli)

    soal_ujian = []
    limit = min(jumlah_soal, len(soal_asli))
    
    count = 0
    for line in soal_asli:
        if count >= limit:
            break
            
        parts = line.split("||", 1)
        if len(parts) < 2: continue
        
        pertanyaan = parts[0]
        jawaban_raw = parts[1].strip()
        jawaban_list = [j.strip() for j in jawaban_raw.split(",")]
        
        if not jawaban_list: continue

        jawaban_benar = jawaban_list[0]
        random.shuffle(jawaban_list)
        
        soal_ujian.append({
            "pertanyaan": pertanyaan,
            "jawaban": jawaban_list,
            "jawaban_benar": jawaban_benar
        })
        count += 1
        
    return soal_ujian

def app_ujian():
    console.clear()
    tampilkan_banner()

    quiz_data = cari_file_soal()
    if not quiz_data:
        console.print("[bold red]Tidak ada file soal yang ditemukan (soal_*.txt)![/bold red]")
        sys.exit()

    menu_options = []
    choices = []
    for key, val in quiz_data.items():
        menu_options.append(f"{key}. {val['display_name']}")
        choices.append(key)
    
    choices.append("99")
    menu_options.append("99. Exit")

    console.print(Panel("\n".join(menu_options), title="Pilih Mata Pelajaran", style="cyan"))
    
    while True:
        pilihan_mapel = Prompt.ask("Masukkan pilihan", choices=choices, default="1")
        if pilihan_mapel == "99":
            sys.exit()
        
        if pilihan_mapel in quiz_data:
            nama_file = quiz_data[pilihan_mapel]["filename"]
            console.print(f"Mapel: {quiz_data[pilihan_mapel]['display_name']} dipilih", style="bold blue")
            break
        else:
            console.print("[bold red]Pilihan tidak valid![/bold red]")
    
    best_data = load_scoreterbaik(nama_file)
    if best_data:
        score_fmt = "{:.1f}%".format(best_data['score'])
        correct_fmt = f"({best_data['benar']}/{best_data['total']} Soal)"
        console.print(Panel(f"Best Score: [bold green]{score_fmt}[/bold green] {correct_fmt}", title="Rekor Anda", style="magenta"))
    else:
        console.print(Panel("Belum ada rekor.", title="Rekor Anda", style="magenta"))

    soal_asli = ambil_soal(nama_file)
    total_soal = len(soal_asli)
    
    if total_soal == 0:
        console.print("[red]Tidak ada soal dalam file ini![/red]")
        return

    #Rule
    max_soal = max(1, int(total_soal * 2 / 3))
    
    console.print(f"Total soal tersedia: {total_soal}")
    console.print(f"Maksimal soal yang bisa dikerjakan (agar tetap acak): {max_soal}")
    
    while True:
        try:
            jumlah_input = Prompt.ask(f"Mau kerjakan berapa soal? (1-{max_soal})", default=str(max_soal))
            jumlah_soal = int(jumlah_input)
            if 1 <= jumlah_soal <= max_soal:
                break
            console.print(f"[red]Masukkan angka antara 1 dan {max_soal}[/red]")
        except ValueError:
             console.print("[red]Masukkan angka valid[/red]")

    if not Prompt.ask("Siap untuk memulai ujian?", choices=["y", "n"], default="y") == "y":
        console.print("Ujian dibatalkan.", style="bold red")
        return

    soal_ujian = buat_soal(soal_asli, jumlah_soal)
    opsi_label = ["A", "B", "C", "D"]

    jawaban_benar = 0
    jawaban_salah = 0
    
    with console.status("[bold green]Memuat soal...", spinner="dots"):
        time.sleep(1)

    for i in range(len(soal_ujian)):
        console.clear()
        tampilkan_banner()
        soal = soal_ujian[i]
        
        #Header
        table_status = Table.grid(expand=True)
        table_status.add_column(justify="center")
        table_status.add_column(justify="center")
        table_status.add_row("[cyan]Soal " + str(i + 1) + "/" + str(len(soal_ujian)) + "[/cyan]", "[green]Benar: " + str(jawaban_benar) + "[/green] | [red]Salah: " + str(jawaban_salah) + "[/red]")
        console.print(Panel(table_status, style="blue"))

        #Pertanyaan
        console.print(Panel("[bold white]" + soal['pertanyaan'] + "[/bold white]", title="Pertanyaan", border_style="bright_blue"))

        #OpsiJawaban
        table_opsi = Table(show_header=False, box=None, expand=True)
        table_opsi.add_column("Pilihan", style="cyan", width=6, no_wrap=True)
        table_opsi.add_column("Jawaban", style="white", ratio=1)

        pilihan_map = {}
        for j in range(len(soal["jawaban"])):
            if j < len(opsi_label):
                label = opsi_label[j]
                text_jawaban = soal["jawaban"][j]
                table_opsi.add_row("[" + label + "]", text_jawaban)
                pilihan_map[label] = text_jawaban
        
        console.print(table_opsi)
        console.print("")

        while True:
            jawaban_user = Prompt.ask("[bold yellow]Pilih jawaban[/bold yellow]").upper()
            if jawaban_user in pilihan_map:
                break
        
        jawaban_asli_user = pilihan_map[jawaban_user]

        if jawaban_asli_user == soal["jawaban_benar"]:
            console.print("Alhamdulillah, Jawaban Benar!", style="bold green")
            jawaban_benar += 1
        else:
            console.print("[bold red]jawaban salah![/bold red]")
            console.print("[bold yellow]InsyaAllah, Selanjutnya pasti benar[/bold yellow]")
            console.print("Jawaban yang benar adalah", soal['jawaban_benar'], style="bold green")
            jawaban_salah += 1
        
        time.sleep(3)

    #HasilAkhir
    console.clear()
    tampilkan_banner()
    
    score = (jawaban_benar / (jawaban_benar + jawaban_salah)) * 100 if (jawaban_benar + jawaban_salah) > 0 else 0
    
    table_hasil = Table(title="Hasil Ujian", show_header=True, header_style="bold magenta", expand=True)
    table_hasil.add_column("Kategori", style="cyan", justify="center")
    table_hasil.add_column("Nilai", style="bold white", justify="center")
    
    table_hasil.add_row("Jawaban Benar", str(jawaban_benar))
    table_hasil.add_row("Jawaban Salah", str(jawaban_salah))
    table_hasil.add_row("Total Soal", str(len(soal_ujian)))
    table_hasil.add_row("Skor Akhir", "{:.1f}%".format(score))

    if score >= 80:
        pesan = "[bold green]MasyaAllah, Luar Biasa! Selamat![/bold green]"
    elif score >= 60:
        pesan = "[bold yellow]Alhamdulillah, Bagus! Tingkatkan lagi.[/bold yellow]"
    else:
        pesan = "[bold red]Jangan menyerah! Coba lagi.[/bold red]"

    #SaveScoreTerbaik
    if simpan_scoreterbaik(nama_file, score, jawaban_benar, len(soal_ujian)):
        console.print(Panel(Align.center("[bold green]REKOR BARU TERCIPTA![/bold green]"), style="gold1"))

    console.print(table_hasil)
    console.print(Panel(Align.center(pesan), border_style="magenta"))

if __name__ == "__main__":
    while True:
        app_ujian()
        if not Prompt.ask("Kembali ke Menu Awal?", choices=["y", "n"], default="y") == "y":
            console.print("App Ditutup.", style="bold red")
            break