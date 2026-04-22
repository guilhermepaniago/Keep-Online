import customtkinter as ctk
import pyautogui
import threading
import time
from PIL import Image, ImageDraw
import pystray
from pystray import MenuItem as item
import sys

# --- CONFIGURAÇÕES ---
SENHA_MESTRA = "91454254" 
ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

class AntiAwayApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Onliner")
        self.geometry("350x450")
        
        # IMPORTANTE: Alteramos o protocolo do botão "X" da janela
        self.protocol('WM_DELETE_WINDOW', self.minimizar_para_tray)
        self.withdraw() 
        
        self.ativo = False
        self.tempo_restante = 0
        self.metodo = ctk.StringVar(value="mouse")
        pyautogui.FAILSAFE = False

        # --- Interface ---
        self.label_titulo = ctk.CTkLabel(self, text="Gerenciador de Presença", font=("Roboto", 20))
        self.label_titulo.pack(pady=20)

        self.entry_tempo = ctk.CTkEntry(self)
        self.entry_tempo.insert(0, "300")
        self.entry_tempo.pack(pady=5)

        self.radio_mouse = ctk.CTkRadioButton(self, text="Mover Mouse", variable=self.metodo, value="mouse")
        self.radio_mouse.pack(pady=5)
        self.radio_shift = ctk.CTkRadioButton(self, text="Pressionar Shift", variable=self.metodo, value="shift")
        self.radio_shift.pack(pady=5)

        self.label_timer = ctk.CTkLabel(self, text="Próxima execução: --")
        self.label_timer.pack(pady=10)

        self.btn_toggle = ctk.CTkButton(self, text="Iniciar", command=self.toggle_script)
        self.btn_toggle.pack(pady=20)

        # Iniciar Tray e Senha
        self.criar_tray_icon()
        self.solicitar_senha()

    def minimizar_para_tray(self):
        """Esconde a janela sem encerrar o processo."""
        self.withdraw()

    def solicitar_senha(self):
        self.login_win = ctk.CTkToplevel(self)
        self.login_win.title("Autenticação")
        self.login_win.geometry("300x150")
        self.login_win.attributes("-topmost", True)
        
        # Se o utilizador fechar a janela de senha sem digitar, não fazemos nada
        self.login_win.protocol('WM_DELETE_WINDOW', self.login_win.destroy)
        
        label = ctk.CTkLabel(self.login_win, text="Introduza a senha:")
        label.pack(pady=10)
        
        self.entry_senha = ctk.CTkEntry(self.login_win, show="*")
        self.entry_senha.pack(pady=5)
        self.entry_senha.focus_set() # Foca o cursor automaticamente
        
        btn = ctk.CTkButton(self.login_win, text="Entrar", command=self.verificar_senha)
        btn.pack(pady=10)
        self.login_win.bind("<Return>", lambda e: self.verificar_senha())

    def verificar_senha(self):
        if self.entry_senha.get() == SENHA_MESTRA:
            self.login_win.destroy()
            self.deiconify() 
            self.state('normal') # Garante que a janela volta ao estado normal
        else:
            self.entry_senha.delete(0, 'end')
            self.entry_senha.configure(placeholder_text="Incorreta!")

    def criar_tray_icon(self):
        # O ícone precisa de rodar num thread separado
        menu = (item('Abrir', self.abrir_com_senha), item('Sair', self.fechar_totalmente))
        img = Image.new('RGB', (64, 64), color=(31, 119, 180))
        d = ImageDraw.Draw(img)
        d.text((15, 15), "AA", fill=(255, 255, 255))
        
        self.icon = pystray.Icon("AntiAway", img, "Anti-Away Pro", menu)
        threading.Thread(target=self.icon.run, daemon=True).start()

    def abrir_com_senha(self):
        # Se a janela já estiver visível, não pede senha de novo
        if not self.winfo_viewable():
            self.solicitar_senha()

    def fechar_totalmente(self, icon=None, item=None):
        """Encerra o script de vez."""
        self.ativo = False
        if self.icon:
            self.icon.stop()
        self.quit() # Encerra o loop do CustomTkinter
        sys.exit()

    def toggle_script(self):
        if not self.ativo:
            self.ativo = True
            self.btn_toggle.configure(text="Parar", fg_color="red")
            threading.Thread(target=self.loop_execucao, daemon=True).start()
        else:
            self.ativo = False
            self.btn_toggle.configure(text="Iniciar", fg_color=["#3B8ED0", "#1F6AA5"])

    def loop_execucao(self):
        while self.ativo:
            try:
                segundos = int(self.entry_tempo.get())
            except: segundos = 300
            
            for i in range(segundos, 0, -1):
                if not self.ativo: break
                self.label_timer.configure(text=f"Próxima execução em: {i}s")
                time.sleep(1)
            
            if self.ativo:
                if self.metodo.get() == "mouse":
                    pyautogui.moveRel(1, 0)
                    pyautogui.moveRel(-1, 0)
                else:
                    pyautogui.press('shift')

if __name__ == "__main__":
    app = AntiAwayApp()
    app.mainloop()