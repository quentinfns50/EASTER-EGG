# terminal du projet Arès

#
#   PB:
#   temps écoulé depuis decollage
#   quand trou dans infos recuperees de ares : xxx;?;zzz,...
#   image pour indiquer X, Y, Z
#

import time
import threading
import tkinter as tk
from time import sleep
from tkinter import Entry, StringVar, Frame, Button, ttk
import serial
import webbrowser
import os
import re  # Pour l'utilisation des expressions régulières
from datetime import datetime
import pytz
from PIL import Image, ImageTk
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
h_demarrage = datetime.now()


compt = 0
compt2 = 0
compt3 = 0
temps = ""
parachute = "OFF"
etape = 0
envoi = StringVar
valeur_t = 0
reception = "rien"
ser = None
lecture_en_cours = False
mode=1

heure_seule = datetime.now().strftime("%H:%M:%S")
der_envoi = "rien"
baud_rate = 9600
port = ""
arduino_port = 'COM1'
histo = ""
portee="???"
delay=0

t, alt = [], []  # Initialiser les listes vides
x1, y1, z1 = [], [], []
x2, y2, z2 = [], [], []
com = []
recup_fichier = ""
decod_time =""
decod_alt =""
decod_anglex =""
decod_angley =""
decod_anglez =""
decod_accx = ""
decod_accy = ""
decod_accz = ""
decod_event = ""
ev1 = ""
ev2 = ""
ev3 = ""
ev4 = ""
ligne_ver = None

# Créer la fenêtre principale
window = tk.Tk()
window.state('zoomed')  # Taille de la fenêtre
window.title("Terminal Arès")
# Définir la couleur de fond de la fenêtre
window.configure(bg="black")

# Définir le chemin du dossier
dossier = r"C:\Users\asus\Desktop\Projet\donnees_de_vol"
# Initialiser une liste pour stocker les fichiers correspondants
fichiers_vol = []


# Créer plusieurs labels avec différents textes et positions
label13 = tk.Label(window, text="DONNEES TELEMETRIQUES", font=("Arial", 12), bg="black", fg="white")
label13.place(x=50, y=100)

label1 = tk.Label(window, text="ANALYSE DE DONNEES", font=("Arial", 12), bg="black", fg="white")

label2 = tk.Label(window, text="Selection du port :", font=("Arial", 12), bg="black", fg="white")
label2.place(x=1090, y=750)
label3 = tk.Label(window, text="Selection du baudrate :", font=("Arial", 12), bg="black", fg="white")
label3.place(x=1090, y=820)

label4 = tk.Label(window, text="Fichier :", font=("Arial", 12), bg="black", fg="white")
label4.place(x=50, y=300)
label15 = tk.Label(window, text="", font=("Arial", 12), bg="black", fg="white")
label15.place(x=120, y=300)

label5 = tk.Label(window, text="Etape du vol :", font=("Arial", 12), bg="black", fg="white")
label5.place(x=50, y=250)
label6 = tk.Label(window, text=etape, font=("Arial", 12), bg="black", fg="white")
label6.place(x=150, y=250)


label7 = tk.Label(window, text="Temps : ", font=("Arial", 12), bg="black", fg="white")
label7.place(x=50, y=830)

label8 = tk.Label(window, text=temps, font=("Arial", 12), bg="black", fg="white")
label8.place(x=120, y=830)

label19 = tk.Label(window, text="HISTORIQUE DES COMMUNICATIONS :", font=("Arial", 10), bg="black", fg="white")
label19.place(x=597, y=650)

label14 = tk.Label(window, text="COMMUNICATIONS", font=("Arial", 12), bg="black", fg="white")
label14.place(x=375, y=650)

label20 = tk.Label(window, text="A portée : ", font=("Arial", 12), bg="black", fg="white")
label20.place(x=50, y=200)

label21 = tk.Label(window, text=portee, font=("Arial", 12), bg="black", fg="white")
label21.place(x=150, y=200)

label12 = tk.Label(window, text="rien", font=("Arial", 12), bg="black", fg="white")
label12.place(x=440, y=830)

label11 = tk.Label(window, text="Envoi :", font=("Arial", 12), bg="black", fg="white")
label11.place(x=375, y=830)

label9 = tk.Label(window, text="Recep :", font=("Arial", 12), bg="black", fg="white")
label9.place(x=375, y=760)

label10 = tk.Label(window, text=reception, font=("Arial", 12), bg="black", fg="white")
label10.place(x=440, y=760)


frame1 = tk.Frame(window)
frame1.place(x=600, y=675)

scrollbar = tk.Scrollbar(frame1)
scrollbar.pack(side=tk.RIGHT, fill=tk.Y) #creer bolc de texte ou on peut pas ecrire

text_box = tk.Text(frame1, height=12, width=55, state="disabled")
text_box.pack()

scrollbar.config(command=text_box.yview)



bouton_mode1 = tk.Button(window, text="TELEMETRIE", width=20, height=2, command=lambda: activer_mode(1), bg="#404040")
bouton_mode2 = tk.Button(window, text="ANALYSE", width=20, height=2, command=lambda: activer_mode(2), bg="lightgray")
bouton_mode1.place(x=50, y=50)
bouton_mode2.place(x=200, y=50)



#bouton pour choisir port com (menu deroulant)
arduino_port = tk.StringVar()
selec_arduino_port = ttk.Combobox(window, textvariable=arduino_port, state="readonly", width=10) #menu deroulant pour choisir baudrate
selec_arduino_port['values'] = ("COM1", "COM2", "COM3", "COM4")
selec_arduino_port.current(0)  # Sélectionne la première option par defaut
selec_arduino_port.place(x=1275, y=750)


#bouton pour choisir baurate (menu deroulant)
baud_rate = tk.StringVar()
selec_baudrate = ttk.Combobox(window, textvariable=baud_rate, state="readonly", width=10) #menu deroulant pour choisir baudrate
selec_baudrate['values'] = ("9600", "115200")
selec_baudrate.current(0)  # Sélectionne la première option par defaut
selec_baudrate.place(x=1275, y=820)





# Frame et Text
infos_frame = tk.Frame(window)
infos_box = tk.Text(infos_frame, height=10, width=50)
infos_box.pack()  # pack à l'intérieur de la frame

# Ajouter du texte
infos_box.insert(tk.END, "com = test de communication\ntest = test des instruments\n"
                         "decollage = decollage\nfichier = creation de fichier de stockage\n"
                         "lecture = recuperer data de AFCOM\nanalyse [fichier] = recup data vers graphique")
infos_box.config(state="disabled")  # rendre non modifiable

texte_visible = False

def infos_text():  # bouton pour afficher/fermer la zone de texte
    global texte_visible
    if texte_visible:
        infos_frame.place_forget()  # cache la frame
        texte_visible = False
    else:
        infos_frame.place(x=50, y=380, width=400, height=200)  # place la frame
        texte_visible = True

# Bouton pour afficher/fermer la zone de texte
infos_button = tk.Button(window, text="Informations", command=infos_text)
infos_button.place(x=50, y=350)




# Création d'une figure matplotlib
fig1 = Figure(figsize=(4, 3), dpi=100, facecolor="black")  # fond
ax1 = fig1.add_subplot(111, facecolor="#171717")  # fond pour les axes

fig2 = Figure(figsize=(4, 3), dpi=100, facecolor="black")  # fond
ax2 = fig2.add_subplot(111, facecolor="#171717")  # fond pour les axes

fig3 = Figure(figsize=(4, 3), dpi=100, facecolor="black")  # fond
ax3 = fig3.add_subplot(111, facecolor="#171717")  # fond pour les axes



# Titres et labels
ax1.set_title("ORIENTATION", color="white", x=0.09, y=0.88)
ax1.set_ylabel("T   /    ANGLE", color="white")
ax1.set_ylim(-180, 180)  # axe Y de -180 a 180
ax1.set_xlim(0, 300)
ax2.set_title("ACCELERATION", color="white", x=0.1, y=0.88)
ax2.set_ylabel("T   /    M/S2", color="white")
ax2.set_ylim(-50, 50)  # axe Y de 0 à 20
ax2.set_xlim(0, 300)
ax3.set_title("ALTITUDE", color="white", x=0.07, y=0.88)
ax3.set_ylabel("T   /    M", color="white")
ax3.set_ylim(0, 2000)  # axe Y de 0 à 20
ax3.set_xlim(0, 300)

# Tracer une ligne horizontale à y = 0 sur toute la largeur
ax1.axhline(y=0, color='white', linewidth=1, linestyle='--')  # couleur, épaisseur, style
ax2.axhline(y=0, color='white', linewidth=1, linestyle='--')  # couleur, épaisseur, style
ax3.axhline(y=0, color='white', linewidth=1, linestyle='--')  # couleur, épaisseur, style
ax3.axhline(y=500, color='white', linewidth=1, linestyle='--')  # couleur, épaisseur, style
ax3.axhline(y=1000, color='white', linewidth=1, linestyle='--')  # couleur, épaisseur, style
ax3.axhline(y=1500, color='white', linewidth=1, linestyle='--')  # couleur, épaisseur, style
ax3.axhline(y=2500, color='white', linewidth=1, linestyle='--')  # couleur, épaisseur, style



# Valeurs des axes (ticks) en blanc
ax1.tick_params(axis='x', colors='white')
ax1.tick_params(axis='y', colors='white')

ax2.tick_params(axis='x', colors='white')
ax2.tick_params(axis='y', colors='white')

ax3.tick_params(axis='x', colors='white')
ax3.tick_params(axis='y', colors='white')

# Légende avec texte blanc et fond transparent
ax1.legend(facecolor="black", edgecolor="white", labelcolor="white")
ax2.legend(facecolor="black", edgecolor="white", labelcolor="white")
ax3.legend(facecolor="black", edgecolor="white", labelcolor="white")



# Intégration du graphique dans Tkinter
canvas1 = FigureCanvasTkAgg(fig1, master=window)
fig1.tight_layout()
canvas1.draw()


canvas2 = FigureCanvasTkAgg(fig2, master=window)
fig2.tight_layout()
canvas2.draw()


canvas3 = FigureCanvasTkAgg(fig3, master=window)
fig3.tight_layout()
canvas3.draw()



def activer_mode(mode):
    global mode_actif
    # Réinitialiser les boutons
    bouton_mode1.config(bg="lightgray")
    bouton_mode2.config(bg="lightgray")
    # Mettre en surbrillance le bouton actif
    if mode == 1:       #mode telemetrie
        bouton_mode1.config(bg="#404040")
        label13.place(x=50, y=100)
        label6.place(x=150, y=250)
        label5.place(x=50, y=250)
        label20.place(x=50, y=200)
        label21.place(x=150, y=200)
        frame1.place(x=600, y=675)
        label19.place(x=597, y=650)
        label2.place(x=1090, y=750)     #selection du port
        label3.place(x=1090, y=820)     #selection du baudrate
        selec_baudrate.place(x=1275, y=820)
        selec_arduino_port.place(x=1275, y=750)
        bouton_ouvrir.place(x=1390, y=748)
        bouton_fermer.place(x=1390, y=795)
        canvas1.get_tk_widget().place_forget()
        canvas2.get_tk_widget().place_forget()
        canvas3.get_tk_widget().place_forget()
        button_graphe1.place_forget()
        button_graphe2.place_forget()
        button_graphe3.place_forget()

        label1.place_forget()
    elif mode == 2:  #mode analyse
        bouton_mode2.config(bg="#404040")
        label13.place_forget()
        label6.place_forget()
        label5.place_forget()
        label20.place_forget()
        label21.place_forget()
        frame1.place_forget()
        label19.place_forget()
        label2.place_forget()       #selection du port
        label3.place_forget()       #selecton du baudrate
        selec_baudrate.place_forget()
        selec_arduino_port.place_forget()
        bouton_ouvrir.place_forget()
        bouton_fermer.place_forget()
        canvas1.get_tk_widget().place(x=550, y=10, width=1000, height=300)
        canvas2.get_tk_widget().place(x=570, y=300, width=980, height=300)


        label1.place(x=50, y=100)
        canvas1.get_tk_widget().place(x=550, y=10, width=1000, height=300)  # position et taille
        canvas2.get_tk_widget().place(x=575, y=300, width=975, height=300)  # position et taille
        canvas3.get_tk_widget().place(x=560, y=595, width=990, height=300)  # position et taille
        button_graphe1.place(x=600, y=50)
        button_graphe2.place(x=600, y=350)
        button_graphe3.place(x=600, y=650)



def add_placeholder(entry, parent_window, placeholder="Écrire ici..."):
    """Ajoute un placeholder à une Entry + retire le focus quand on clique ailleurs."""

    def on_focus_in(event):
        if entry.get() == placeholder:
            entry.delete(0, tk.END)
            entry.config(fg="black")

    def on_focus_out(event):
        if entry.get() == "":
            entry.insert(0, placeholder)
            entry.config(fg="grey")

    # Configuration initiale
    entry.insert(0, placeholder)
    entry.config(fg="grey")

    # Bind focus events
    entry.bind("<FocusIn>", on_focus_in)
    entry.bind("<FocusOut>", on_focus_out)

    # Gestion du clic ailleurs dans la fenêtre
    def focus_outside(event):
        # Si le clic n'est pas dans l'entry → on retire le focus
        if event.widget != entry:
            parent_window.focus_set()

    parent_window.bind("<Button-1>", focus_outside)



def plein_ecran_graphe(num, x, y, z):
    import numpy as np

    if not t:
        histo = f"IMPOSSIBLE D'OUVRIR {num}\nEntrez fichier pour analyse"
        text_box.config(state="normal")
        text_box.insert(tk.END, histo + "\n")
        text_box.see(tk.END)
        text_box.config(state="disabled")
        window.focus_set()
        return

    fenetre = tk.Toplevel(window)
    fenetre.title(f"GRAPHIQUE {num}")
    fenetre.geometry("1400x800+50+50")
    fenetre.lift()
    fenetre.bind("<Button-1>", lambda event: fenetre.focus_set())

    # --- Labels de base ---
    labels = {}
    for name, y_pos, fg in [("t", 300, None), ("X", 350, "#0800DE"), ("Y", 375, "#DE0000"), ("Z", 400, "#00DE16")]:
        labels[name] = tk.Label(fenetre, text=f"{name} =", font=("Arial", 12), bg="#f0f0f0", fg=fg)
        labels[name].place(x=75, y=y_pos)
    labels["valX"] = tk.Label(fenetre, text="", font=("Arial", 12), bg="#f0f0f0")
    labels["valX"].place(x=130, y=350)
    labels["valY"] = tk.Label(fenetre, text="", font=("Arial", 12), bg="#f0f0f0")
    labels["valY"].place(x=130, y=375)
    labels["valZ"] = tk.Label(fenetre, text="", font=("Arial", 12), bg="#f0f0f0")
    labels["valZ"].place(x=130, y=400)
    labels["point"] = tk.Label(fenetre, text="Point réel :", font=("Arial", 12), bg="#f0f0f0")
    labels["point"].place(x=75, y=450)
    labels["status"] = tk.Label(fenetre, text="", font=("Arial", 12), bg="#f0f0f0")
    labels["status"].place(x=150, y=450)
    labels["error"] = tk.Label(fenetre, text="", font=("Arial", 12), bg="#f0f0f0", fg="red")
    labels["error"].place(x=180, y=300)

    # --- Zone graphique ---
    frame_graph = tk.Frame(fenetre, width=1300, height=700, bg="grey")
    frame_graph.place(x=300, y=-50)

    fig = Figure(figsize=(12, 9), dpi=100, facecolor="#f0f0f0")
    ax = fig.add_subplot(111, facecolor="white")

    # --- Tracé avec segments pointillés pour valeurs interpolées ---
    def plot_segments(t, data, color, label_name):
        data = np.array([v if v is not None else np.nan for v in data])
        start = 0
        while start < len(data):
            while start < len(data) and np.isnan(data[start]):
                start += 1
            if start >= len(data):
                break
            end = start
            while end + 1 < len(data) and not np.isnan(data[end + 1]):
                end += 1
            # segment réel
            ax.plot(t[start:end+1], data[start:end+1], color=color, linestyle='-', marker='o', markersize=2, label=label_name if start==0 else "")
            # segment interpolé après trous
            if end + 1 < len(data):
                next_valid = end + 1
                while next_valid < len(data) and np.isnan(data[next_valid]):
                    next_valid += 1
                if next_valid < len(data):
                    ax.plot([t[end], t[next_valid]], [data[end], data[next_valid]], color=color, linestyle='--', marker='o', markersize=2,)
            start = end + 1

    if x is not None: plot_segments(t, x, "#0800DE", "X")
    if y is not None: plot_segments(t, y, "#DE0000", "Y")
    if z is not None: plot_segments(t, z, "#00DE16", "Z")

    ax.set_xlim(0, max(t) + 1 if t else 10)
    ax.axhline(y=0, color='black', linewidth=1, linestyle='--')

    if num == "ORIENTATION":
        ax.set_title(f"{num}")
        ax.set_ylabel("S : °")
        ax.set_ylim(-250, 250)
    elif num == "ACCELERATION":
        ax.set_title(f"{num}")
        ax.set_ylabel("M2 / S")
        ax.set_ylim(-80, 80)
    elif num == "ALTITUDE":
        ax.set_title(f"{num}")
        ax.set_ylabel("S : M")
        ax.set_ylim(0, 2500)

    ax.legend(facecolor="white", edgecolor="black", labelcolor="black")
    ax.tick_params(axis='x', colors='black')
    ax.tick_params(axis='y', colors='black')

    canvas = FigureCanvasTkAgg(fig, master=frame_graph)
    canvas.draw()
    canvas.get_tk_widget().pack(fill="both", expand=True)

    entry = tk.Entry(fenetre, width=10)
    entry.place(x=100, y=303)
    add_placeholder(entry, fenetre)

    # --- Ligne verticale pour point choisi ---
    ligne_ver = None

    def miseajour_graphe(valeur_t):
        nonlocal ax, ligne_ver

        # --- Supprimer ligne verticale si hors plage ---
        if valeur_t < min(t) or valeur_t > max(t):
            if ligne_ver is not None:
                ligne_ver.remove()
                ligne_ver = None
                canvas.draw()
            labels["status"].config(text="Hors plage")
            for l in ["valX","valY","valZ"]:
                labels[l].config(text="XXX")
            return

        # --- Créer ou mettre à jour la ligne verticale ---
        if ligne_ver is not None:
            ligne_ver.remove()
        ligne_ver = ax.axvline(x=valeur_t, color='grey', linewidth=1, linestyle='--')
        canvas.draw()

        # --- Interpolation ---
        def interp(data):
            if data is None:
                return None
            indices = [i for i, v in enumerate(data) if v is not None]
            if not indices:
                return None
            i_prec = max([i for i in indices if t[i] <= valeur_t], default=None)
            i_suiv = min([i for i in indices if t[i] >= valeur_t], default=None)
            if i_prec is None or i_suiv is None:
                return None
            if i_prec == i_suiv:
                return data[i_prec]
            dt = t[i_suiv] - t[i_prec]
            return data[i_prec] + (valeur_t - t[i_prec]) * (data[i_suiv] - data[i_prec]) / dt

        x_val = interp(x)
        y_val = interp(y)
        z_val = interp(z)

        labels["valX"].config(text=f"{x_val:.3f}" if x_val is not None else "XXX")
        labels["valY"].config(text=f"{y_val:.3f}" if y_val is not None else "XXX")
        labels["valZ"].config(text=f"{z_val:.3f}" if z_val is not None else "XXX")

        exact = valeur_t in t
        labels["status"].config(text="OUI" if exact else "INTERPOLÉ")

    def recup_entry(event):
        valeur_t = event.widget.get().strip()
        fenetre.focus_set()
        try:
            valeur_t = float(valeur_t)
            labels["error"].config(text="")
            miseajour_graphe(valeur_t)
        except ValueError:
            labels["error"].config(text="ERROR")
            labels["status"].config(text="NON")

    entry.bind("<Return>", recup_entry)

button_graphe1 = tk.Button(window,
                text="Plein écran", command=lambda: plein_ecran_graphe("ORIENTATION", x1, y1, z1))
button_graphe2 = tk.Button(window,
                text="Plein écran", command=lambda: plein_ecran_graphe("ACCELERATION", x2, y2, z2))
button_graphe3 = tk.Button(window,
                text="Plein écran", command=lambda: plein_ecran_graphe("ALTITUDE", x=None, y= None, z=alt))


# Liste tous les fichiers dans le dossier
for fichier in os.listdir(dossier):
    # Vérifier si le nom commence par "vol_" et se termine par un nombre
    match = re.match(r"vol_(\d+)", fichier)
    if match:
        # Extraire le nombre après "vol_"
        fichiers_vol.append((fichier, int(match.group(1))))

# Vérifier s'il y a des fichiers correspondants
if fichiers_vol:
    # Trouver le fichier avec le plus grand nombre
    fichier_max = max(fichiers_vol, key=lambda x: x[1])
    nouveau_x = fichier_max[1] + 1
    nouveau_nom = f"vol_{nouveau_x}.txt"  # Ou autre extension si nécessaire
    fichier = nouveau_nom
    nouveau_fichier_path = os.path.join(dossier, nouveau_nom)

def ouvrir_fichier():       #creer nouveau fichier .txt pour stockage
    with open(nouveau_fichier_path, "w") as nouveau_fichier:
        nouveau_fichier.write(f"# Vol n.{nouveau_x} du {h_demarrage}\n")
        nouveau_fichier.write("time;atlitude;anglex;angley;anglez;accx;accy;accz;comm\n")
        histo = f"Creation de fichier de stockage {nouveau_nom}"
        text_box.config(state="normal")  # reactiver textbox pour modif
        text_box.insert(tk.END, histo + "\n")  #
        text_box.see(tk.END)  # Fait défiler jusqu'à la dernière ligne
        text_box.config(state="disabled")
        window.focus_set()  # deselectionner entry





# Fonction pour ouvrir le port série
def ouvrir_port():
    global ser, lecture_en_cours, port
    port = selec_arduino_port.get()  # Récupère la valeur de la combobox
    baud = int(baud_rate.get())  # Convertit la chaîne en int

    try:
        ser = serial.Serial(port, baud, timeout=1)
        histo = f"{port} ouvert à {baud} bauds"
        text_box.config(state="normal")  # reactiver textbox pour modif
        text_box.insert(tk.END, histo + "\n")  #
        text_box.see(tk.END)  # Fait défiler jusqu'à la dernière ligne
        text_box.config(state="disabled")
        window.focus_set()  # deselectionner entry
        lecture_en_cours = True
        # Démarrer le thread de lecture
        thread1 = threading.Thread(target=lire, daemon=True)
        thread1.start()
    except serial.SerialException as e:
        ser = None
        lecture_en_cours = False
        histo = f"impossible d'ouvrir {port} à {baud} bauds"
        text_box.config(state="normal")  # reactiver textbox pour modif
        text_box.insert(tk.END, histo + "\n")  #
        text_box.see(tk.END)  # Fait défiler jusqu'à la dernière ligne
        text_box.config(state="disabled")
        window.focus_set()  # deselectionner entry

# Fonction pour fermer le port série
def fermer_port():
    global ser, lecture_en_cours, port
    lecture_en_cours = False
    ser = None

    histo = f"{port} fermé"
    text_box.config(state="normal")  # reactiver textbox pour modif
    text_box.insert(tk.END, histo + "\n")  #
    text_box.see(tk.END)  # Fait défiler jusqu'à la dernière ligne
    text_box.config(state="disabled")
    if ser and ser.is_open:
        ser.close()


# Boutons pour ouvrir/fermer le port
bouton_ouvrir = tk.Button(window, text="Ouvrir Port", command=ouvrir_port)
bouton_fermer = tk.Button(window, text="Fermer Port", command=fermer_port)
bouton_ouvrir.place(x=1390, y=748)
bouton_fermer.place(x=1390, y=795)



def deselect(event):       #fonction pour eviter que texte reste selectionné apres selection
    window.focus()  # Déplace le focus sur la fenêtre principale
selec_arduino_port.bind("<<ComboboxSelected>>", deselect)
selec_baudrate.bind("<<ComboboxSelected>>", deselect)







entry0 = tk.Entry(window, width=30)  # endroit ou renter texte avec largeur de 30 caractères
entry0.place(x=375, y=700)
add_placeholder(entry0, window)

def recup_entry(event) :  #recup contenu entry dans envoi
    global envoi
    entry = event.widget  # récupère automatiquement l'Entry qui a reçu l'événement
    envoi = entry.get()
    entry.delete(0, tk.END)
    window.focus_set()
    afficher_message()

def afficher_message(event=None):
    global fichier, heure_seule
    text_box.config(state="normal")  # reactiver textbox pour modif

    if envoi in ("com", "test", "decollage", "fichier", "lecture", "erase", "stop"):
        histo = f"{heure_seule} => {envoi}" #recuperer donnees et temps
        text_box.insert(tk.END, histo + "\n")  #
    elif envoi.startswith("analyse") :
        histo = f"{heure_seule} => {envoi}" #recuperer donnees et temps
        text_box.insert(tk.END, histo + "\n")  #
    elif envoi == "ifawartburg":
        webbrowser.open("https://open.spotify.com/album/0WAxYmpYH1Fu6I5lk1xAi9?si=ZlHGqOGcTJ-bVvfakmS3Qw")
    elif envoi == "t'es pd ?":
        webbrowser.open("https://www.youtube.com/watch?v=T6jLL7ycJhY")
    elif envoi == "trumpasmr":
        webbrowser.open("https://www.youtube.com/shorts/UlWVM5YQJ_Y")
    else :
        histo = f'{heure_seule} => SYNTAX ERROR "{envoi}" UNKWOWN'  # recuperer donnees et temps
        text_box.insert(tk.END, histo + "\n")  #

    text_box.see(tk.END)  # Fait défiler jusqu'à la dernière ligne
    text_box.config(state="disabled")
    window.focus_set()   #deselectionner entry0
    if envoi.strip():  # Vérifie que le champ n'est pas vide
        label12['text'] = envoi
        entry0.delete(0, tk.END)  # Efface le contenu de l'Entry après envoi


 #   if envoi == "com" :

 #   if envoi == "test" :

  #  if envoi == "decollage" :

    if envoi == "fichier" :
        ouvrir_fichier()
        label15.config(text=fichier)
    if envoi == "lecture":
        decoder()
    if envoi.startswith("analyse") :
        fichier_analyse = envoi.replace("analyse ", "")  # retire "analyser " au début
        fichier_analyse_path = f"C:/Users/asus/Desktop/Projet/donnees_de_vol/{fichier_analyse}.txt"
        analyser(fichier_analyse_path, fichier_analyse)


# Associer la touche Entrée à la fonction lire message
entry0.bind("<Return>", recup_entry)


def compteur():              #afficher temps depuis demarrage terminal
    while True:
        global temps
        time.sleep(0.01)
        temps = datetime.now()
        heure_seule = temps.strftime("%H:%M:%S")
        label8.config(text=temps)
thread2 = threading.Thread(target=compteur, daemon=True)


def vol_portee():  # verifier si ares toujours accessible par radio
    while True:
        if etape == 3:
            global temps, portee, delay, ev4
            if reception == "m":
                portee = "OK"
                delay = 0
            delay += 0.01
            time.sleep(0.01)
            if delay > 3:  # si 3 secondes sans recevoir "m", alors comm perdue
                portee = "Perdue"
                ev4 = f"# communication avec afcom perdue à {heure_seule}"
thread3 = threading.Thread(target=vol_portee, daemon=True)


def decoder():    #decoder la receprion des donnees stockés
    global decod_time, decod_alt, decod_anglex, decod_angley, decod_anglez, decod_accx, decod_accy, decod_accz, decod_event, etape, portee
    time.sleep(2)
    if ser.in_waiting > 0:  # Vérifie si des données sont disponibles
        reception = ser.readline().decode('utf-8').strip()
        label10.config(text=reception)
        histo = f"{heure_seule} <= {reception}"
        text_box.config(state="normal")  # reactiver textbox pour modif
        text_box.insert(tk.END, histo + "\n")  #
        text_box.see(tk.END)  # Fait défiler jusqu'à la dernière ligne
        text_box.config(state="disabled")
    if reception == "y":
        histo = f"{heureseule} <= debut de transmission"
        text_box.config(state="normal")  # reactiver textbox pour modif
        text_box.insert(tk.END, histo + "\n")
        text_box.see(tk.END)  # Fait défiler jusqu'à la dernière ligne
        text_box.config(state="disabled")
        while reception != "z":  #tant que message de fin "z" pas recu
            time.sleep(0.002)
            if ser.in_waiting > 0:  # Vérifie si des données sont disponibles
                reception = ser.readline().decode('utf-8').strip()
            decod_time = reception.split("A")[0]
            decod_alt = reception.split("A")[1].split("B")[0]
            decod_anglex = reception.split("B")[1].split("C")[0]
            decod_angley = reception.split("C")[1].split("D")[0]
            decod_anglez = reception.split("D")[1].split("E")[0]
            decod_accx = reception.split("E")[1].split("F")[0]
            decod_accy = reception.split("F")[1].split("G")[0]
            decod_accz = reception.split("G")[1].split("H")[0]
            decod_event = reception.split("H")[1]
            with open(nouveau_fichier_path, "a") as nouveau_fichier:
                nouveau_fichier.write(f"{decod_time};{decod_alt};{decod_anglex};{decod_angley};{decod_anglez};{decod_accx};{decod_accy};{decod_accz};{decod_event}\n")
        histo = f"{round(temps, 2)} <= fin de transmission"
        text_box.config(state="normal")  # reactiver textbox pour modif
        text_box.insert(tk.END, histo + "\n")
        text_box.see(tk.END)  # Fait défiler jusqu'à la dernière ligne
        text_box.config(state="disabled")



    



def lire():     #lire donnees recues de afcom durant vol
    global ser, lecture_en_cours, reception, etape, ev1, ev2, ev3
    while lecture_en_cours and ser:
        if ser.in_waiting > 0:  # Vérifie si des données sont disponibles
            reception = ser.readline().decode('utf-8').strip()
            label10.config(text=reception)
            heure_seule = temps.strftime("%H:%M:%S")
            histo = f"{heure_seule} <<< {reception}"
            text_box.config(state="normal")  # reactiver textbox pour modif
            text_box.insert(tk.END, histo + "\n")  #
            text_box.see(tk.END)  # Fait défiler jusqu'à la dernière ligne
            text_box.config(state="disabled")
            if reception == "connexion établie avec Arès":
                etape = 1
                ev1 = f"# {heure_seule} : Connexion avec Afcom établie"
            if reception == "phase de vol amorcée":
                etape = 3
                ev2 = f"# {heure_seule} : Phase de vol amorcée"
                thread3.start()
            if reception == "vol stoppé":
                etape = 0
                ev3 = f"# {heure_seule} : Phase de vol stoppée"
            if reception == "t0":
                with open(nouveau_fichier_path, "a") as nouveau_fichier:
                    nouveau_fichier.write(f"t0 (AFCOM) = {datetime.now()}PC")

def analyser(fichier_analyse_path, fichier_analyse) :        #analyser donnees de fichie rpour creer graphique
    global heure_seule
    t.clear()
    alt.clear()
    x1.clear()
    y1.clear()
    z1.clear()
    x2.clear()
    y2.clear()
    z2.clear()
    com.clear()
    i=0
    nligne=0
    ligne=""
    unefois=0
    if os.path.exists(fichier_analyse_path):
        with open(fichier_analyse_path, "r") as f:
            label15.configure(text=fichier_analyse)
            histo = f"ANALYSE DU FICHIER {fichier_analyse}"
            text_box.config(state="normal")  # reactiver textbox pour modif
            text_box.insert(tk.END, histo + "\n")  #
            text_box.see(tk.END)  # Fait défiler jusqu'à la dernière ligne
            text_box.config(state="disabled")
            while ligne != "y" :            #y= indicateur de départ
                nligne = nligne +1          #ligne suivante
                ligne = f.readline().strip() #recup ligne en enlevent \n etc
                if nligne > 10 :
                    label15.configure(text="ERROR")
                    histo = f"FICHIER {fichier_analyse} VIDE"
                    text_box.config(state="normal")  # reactiver textbox pour modif
                    text_box.insert(tk.END, histo + "\n")  #
                    text_box.see(tk.END)  # Fait défiler jusqu'à la dernière ligne
                    text_box.config(state="disabled")
                    return          #si 10 lignes sans rien, quitter fichier (vide)
                if ligne == "y" :
                    nligne=0
                    while ligne != "z" :
                        if unefois == 0 :
                            ligne = f.readline().strip()
                            unefois = 1
                        if ligne != '' :   #verifier que ligne est pas vide
                            valeurs = ligne.split(";")
                            t.append(safe_float(valeurs[0]))
                            alt.append(safe_float(valeurs[1]))
                            x1.append(safe_float(valeurs[2]))
                            y1.append(safe_float(valeurs[3]))
                            z1.append(safe_float(valeurs[4]))
                            x2.append(safe_float(valeurs[5]))
                            y2.append(safe_float(valeurs[6]))
                            z2.append(safe_float(valeurs[7]))
                            com.append(valeurs[8] if len(valeurs) > 8 else "")
                        ligne = f.readline().strip()
                        if ligne == '' :
                            i = i+1
                        if i > 10 :
                            tracer()
                            return
                    tracer()
                    return
    else :
        histo = f"{heure_seule} FICHIER {fichier_analyse} INTROUVABLE"
        text_box.config(state="normal")  # reactiver textbox pour modif
        text_box.insert(tk.END, histo + "\n")
        text_box.see(tk.END)  # Fait défiler jusqu'à la dernière ligne
        text_box.config(state="disabled")
        label15.configure(text="ERROR")
        return

def safe_float(val):
    try:
        if val.strip().lower() == "none" or val.strip() == "":
            return None
        return float(val)
    except ValueError:
        return None



def tracer() :# Tracé de la courbe

    ax1.clear()
    ax2.clear()
    ax3.clear()

    # Axes 1
    if t != '' :
        if x1 != '' :
            ax1.plot(t, x1, marker="o", linestyle="-", color="#0800DE", label="X")
        if y1 != '' :
            ax1.plot(t, y1, marker="o", linestyle="-", color="#DE0000", label="Y")
        if z1 != '' :
            ax1.plot(t, z1, marker="o", linestyle="-", color="#00DE16", label="Z")
        ax1.set_xlim(0, max(t) + 1 if t else 10)
    ax1.axhline(y=0, color='white', linewidth=1, linestyle='--')
    ax1.set_title("ORIENTATION", color="white", x=0.09, y=0.88)
    ax1.set_ylabel("S : M", color="white")
    ax1.set_ylim(-180, 180)
    ax1.legend(facecolor="black", edgecolor="white", labelcolor="white")
    ax1.tick_params(axis='x', colors='white')
    ax1.tick_params(axis='y', colors='white')

    # Axes 2
    if t != '' :
        if x2 != '':
            ax2.plot(t, x2, marker="o", linestyle="-", color="#0800DE", label="X")
        if y2 != '':
            ax2.plot(t, y2, marker="o", linestyle="-", color="#DE0000", label="Y")
        if z2 != '':
            ax2.plot(t, z2, marker="o", linestyle="-", color="#00DE16", label="Z")
        ax2.set_xlim(0, max(t) + 1 if t else 10)
    ax2.axhline(y=0, color='white', linewidth=1, linestyle='--')
    ax2.set_title("ACCELERATION", color="white", x=0.1, y=0.88)
    ax2.set_ylabel("M/S2 / S", color="white")
    ax2.set_ylim(-80, 80)

    ax2.legend(facecolor="black", edgecolor="white", labelcolor="white")
    ax2.tick_params(axis='x', colors='white')
    ax2.tick_params(axis='y', colors='white')

    # Axes 3
    if t != '' :
        if alt != '' :
            ax3.plot(t, alt, marker="o", linestyle="-", color="#0800DE", label="Altitude")
        ax3.set_xlim(0, max(t) + 1 if t else 10)
    for yline in [0, 500, 1000, 1500, 2500]:
        ax3.axhline(y=yline, color='white', linewidth=1, linestyle='--')
    ax3.set_title("ALTITUDE", color="white", x=0.07, y=0.88)
    ax3.set_ylabel("S : M", color="white")
    ax3.set_ylim(0, 2000)
    ax3.legend(facecolor="black", edgecolor="white", labelcolor="white")
    ax3.tick_params(axis='x', colors='white')
    ax3.tick_params(axis='y', colors='white')

    # Actualiser les canvases
    canvas1.draw()
    canvas2.draw()
    canvas3.draw()


thread2.start()



# Lancer la boucle principale
window.mainloop()
