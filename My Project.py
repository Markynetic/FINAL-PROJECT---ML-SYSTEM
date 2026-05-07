import tkinter as tk
from tkinter import ttk, simpledialog, messagebox
import random
import json

def load_leaderboard():
    try:
        with open("leaderboard.json", "r") as file: #ito ay para magcreate or open ng file then read it
            data = json.load(file)
            # Ibabalik nito ang 'teams' list at 'leaderboard' dict galing sa file
            return data.get("teams", []), data.get("leaderboard", {})
    except:
        return [], {}

def save_leaderboard():
    
    data_to_save = {
        "teams": teams,
        "leaderboard": leaderboard
    }
    with open("leaderboard.json", "w") as file: #ito ay para magcreate or open ng file then write it
        json.dump(data_to_save, file, indent=4)


PASSWORD = "admin123"


teams, leaderboard = load_leaderboard()

matches = []
lucky = []

BG_COLOR = "#f0f2f5"
ACCENT_COLOR = "#4a90e2"
TEXT_COLOR = "#333333"


# 1st function: Register team
def register_team():
    team = simpledialog.askstring("Register Team", "Enter team name:") #yung simpledialog ay maga popup ng input box
    if not team: return
    
    # Chinecheck kung existing na ang team para hindi mag-duplicate
    if team in teams:
        messagebox.showerror("Error", "Team already exists!") #yung messagebox mag popop up lang ng error message na team already exist
    else:
        teams.append(team) #mag aadd na sa team na list
        save_leaderboard() # Save teams list permanently
        update_listbox(teams, f"{team} has been registered!")

# 2nd function: View Teams
def view_teams():
    if not teams:
        messagebox.showwarning("Empty", "No teams registered yet.") #yung messagebox mag popop up lang ng warning message na no team registered
        return
    update_listbox(teams)

# 3rd function: Delete Team
def delete_team():
    if not teams:
        messagebox.showwarning("Error", "No teams registered yet.") #yung messagebox mag popop up lang ng warning message na no team registered
        return
        
    name = simpledialog.askstring("Delete Team", "Enter team name to delete:") #yung simpledialog ay maga popup ng input box
    if not name: return

    # Tinatanggal ang team sa main list at sa leaderboard database
    if name in teams:
        teams.remove(name)
        if name in leaderboard:
            del leaderboard[name]
        save_leaderboard() # Save changes permanently
        update_listbox(teams, f"Team '{name}' has been successfully deleted!")
    else:
        messagebox.showerror("Error", "Team not found in registered teams.") #yung messagebox mag popop up lang ng error message na team already exist

# 4th function: Generate matches 
def generate_matches():
    enter = simpledialog.askstring("Password", "Enter Admin Password:", show='*') #yung simpledialog ay maga popup lagn ang input box
    if enter != PASSWORD:
        messagebox.showerror("Error", "Wrong password!") #yung messagebox mag popop up lang ng error message na wrong password
        return

    # Kailangan ng atleast 2 teams para makapag generate ng matches
    if len(teams) < 2:
        messagebox.showerror("Error", "You need at least 2 teams to generate matches.") #yung messagebox mag popop up lang ng error message na need 2 teams to generate matches
        return

    matches.clear() #para maalis yung mga previous matches kapag nag generate ulit
    lucky.clear() #para maalis yung mga previous lucky teams kapag nag generate ulit
    shuffled_teams = teams.copy() 
    
    random.shuffle(shuffled_teams) #nirereorder niya lnag yung list randomly 

    for i in range(0, len(shuffled_teams), 2): #loop para mag iterate sa list ng teams ng 2 para makapag pair sila
        if i + 1 < len(shuffled_teams): #check kung may next team para mapair sila, if wala proceed sa else
            matches.append(f"{shuffled_teams[i]} vs {shuffled_teams[i+1]}") #if meron pair, magigging string lang like team a vs team b then add sa match list
        else:
            lucky.append(f"{shuffled_teams[i]} (BYE)") # If odd number ang teams, may isang "BYE" or advance agad

    view_matches() #para mashow na yung mga matches sa listbox after mag generate

def view_matches():
    display.delete(0, tk.END)
    if not matches and not lucky:
        display.insert(tk.END, "No matches generated yet.")
        return
    for m in matches: display.insert(tk.END, f"  ⚔️ {m}")
    for b in lucky: display.insert(tk.END, f"  ⭐ {b}")

# 5th function: Record Win/Loss
def add_score():
    enter = simpledialog.askstring("Password", "Enter Admin Password:", show='*')
    if enter != PASSWORD:
        messagebox.showerror("Error", "Access denied.")
        return

    if not teams:
        messagebox.showwarning("No Teams", "Please register teams first.")
        return

    team = simpledialog.askstring("Record Result", "Enter team name:")
    if not team or team not in teams:
        messagebox.showerror("Not Found", "Team not found.")
        return
    
    if team not in leaderboard:
        leaderboard[team] = {"wins": 0, "losses": 0}

    is_win = messagebox.askyesno("Result", f"Did {team} win the match?") #askyesno ay mag popop up lagn siya na tanong kung yes or no
    
    if is_win:
        leaderboard[team]["wins"] += 1
    else:
        leaderboard[team]["losses"] += 1
        
    save_leaderboard() 
    show_leaderboard()

# DATA structure QUICK SORT ALGORITHM
def partition(arr, low, high):
    pivot = arr[high][1]["wins"]
    i = low - 1
    for j in range(low, high):
        if arr[j][1]["wins"] > pivot:
            i += 1
            arr[i], arr[j] = arr[j], arr[i]
    arr[i + 1], arr[high] = arr[high], arr[i + 1]
    return i + 1

def quick_sort(arr, low, high):
    if low < high:
        pi = partition(arr, low, high)
        quick_sort(arr, low, pi - 1)
        quick_sort(arr, pi + 1, high)

def show_leaderboard():
    display.delete(0, tk.END)
    if not leaderboard:
        display.insert(tk.END, "No matches recorded yet.")
        return

    lb_list = list(leaderboard.items())
    
    quick_sort(lb_list, 0, len(lb_list) - 1)
    
    display.insert(tk.END, f"{'TEAM':<15} | {'W':<3} | {'L':<3}")
    display.insert(tk.END, "-" * 30)
    
    for team, stats in lb_list:
        w = stats.get("wins", 0)
        l = stats.get("losses", 0)
        display.insert(tk.END, f"🏆 {team:<12} | {w:<3} | {l:<3}")

def reset_leaderboard():
    if messagebox.askyesno("Reset", "Clear all scores?"):
        leaderboard.clear()
        save_leaderboard() 
        show_leaderboard()

def update_listbox(data_list, msg=None):
    display.delete(0, tk.END)
    for item in data_list:
        display.insert(tk.END, f" • {item}")
    if msg: messagebox.showinfo("Info", msg)

# UI SETUP
root = tk.Tk() #para mag open ng window
root.title("ML REGISTRATION AND MATCHMAKING SYSTEM") #title ng window
root.geometry("450x700") #size ng window
logo = tk.PhotoImage(file="ML LOGO.png")
root.iconphoto(True, logo)
root.configure(bg=BG_COLOR) #bg color ng window
style = ttk.Style()
style.theme_use('clam')
style.configure("TButton",
                font=("Bahnschrift", 12, "bold"),
                padding=(15, 10),
                borderwidth="1",
                relief="flat",
                background="#000000",
                foreground="white") #style ng button font paddding at bg color
style.map("TButton",
    background=[('active', '#5e5e59')], # Magiging dark gray imbes na white
    foreground=[('active', 'white')]    # Panatilihing white ang font
)
style.configure("Header.TLabel",
                font=("Impact", 14),
                background=BG_COLOR) #style ng header

main_frame = tk.Frame(root, bg="#4a90e2", padx=20, pady=20) #main frame naglagay ako ng padding para di nakadiki sa edge ang mga element
main_frame.pack(fill="both", expand=True) #para mafil niya yung buong window at pwede maexpand kapag ni resize natin

header = ttk.Label(main_frame, text="TOURNAMENT CONTROL", style="Header.TLabel", padding=(8,7)) #display the header and apply yung style na ginawa sa taas 
header.pack(pady=(0, 15)) #para maglagay ng space sa baba ng header

btn_frame = tk.Frame(main_frame, bg="#4a90e2") #nasa loob ng main frame yung btn frame para organize 
btn_frame.pack(fill="x") #para fill niya yung horizontal space right to left 

actions = [
    ("Register Team", register_team),
    ("View All Teams", view_teams),
    ("Delete Team", delete_team), 
    ("Generate Matches", generate_matches),
    ("Show Matches", view_matches)
]

for i, (text, cmd) in enumerate(actions): 
    btn = ttk.Button(btn_frame, text=text, command=cmd) #para pagclinick magana na yung mga functions
    btn.pack(fill="x", pady=2)

lb_label = ttk.Label(main_frame,
                     text="LEADERBOARD SYSTEM",
                     style="Header.TLabel",
                     padding=(8,7)) #header lang
lb_label.pack(pady=(20, 10)) #para maglagay ng space sa taas at baba n header

lb_btn_frame = tk.Frame(main_frame, bg="#4a90e2") #another frame
lb_btn_frame.pack(fill="x")

ttk.Button(lb_btn_frame, text="Record Score", command=add_score).pack(side="left", expand=True, fill="x", padx=2) #ito yung element na pasok sa frame padx left and right space pady top and bottom
ttk.Button(lb_btn_frame, text="Leaderboards", command=show_leaderboard).pack(side="left", expand=True, fill="x", padx=2) 
ttk.Button(lb_btn_frame, text="Reset", command=reset_leaderboard).pack(side="left", expand=True, fill="x", padx=2)

display_label = tk.Label(main_frame, text="Results & Lists", bg=BG_COLOR, fg="#000000", font=("Segoe UI", 9, "bold"))
display_label.pack(pady=(20, 0), anchor="s")

display = tk.Listbox(
    main_frame, 
    font=("Bahnschrift", 10, "bold"), 
    fg=TEXT_COLOR, 
    bg="white", 
    borderwidth=1, 
    highlightthickness=1,
    highlightcolor=ACCENT_COLOR,
    selectbackground=ACCENT_COLOR
)
display.pack(fill="both", expand=True, pady=5)

root.mainloop()