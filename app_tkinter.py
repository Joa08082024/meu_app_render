import tkinter as tk
from tkinter import ttk, messagebox
import requests
from datetime import date
import pandas as pd

API_URL = "https://conversor.rf.gd/api.php"  # URL do seu api.php

# --- Funções utilitárias ---
def limpar_frame_principal():
    for widget in frame_principal.winfo_children():
        widget.destroy()

# --- Cadastro de usuários ---
def mostrar_cadastro():
    limpar_frame_principal()
    tk.Label(frame_principal, text="Cadastro de Usuários", font=("Arial", 16)).pack(pady=20)

    tk.Label(frame_principal, text="Nome:").pack()
    entry_nome = tk.Entry(frame_principal)
    entry_nome.pack()

    tk.Label(frame_principal, text="Data de cadastro:").pack()
    entry_data = tk.Entry(frame_principal)
    entry_data.insert(0, date.today().strftime("%Y-%m-%d"))
    entry_data.pack()

    def salvar_usuario():
        nome = entry_nome.get().strip()
        data_cadastro = entry_data.get().strip()
        if not nome or not data_cadastro:
            messagebox.showwarning("Atenção", "Preencha todos os campos")
            return
        payload = {"acao":"inserir_usuario","nome":nome,"data_cadastro":data_cadastro}
        try:
            r = requests.post(API_URL, json=payload)
            resp = r.json()
            if resp.get("status") == "ok":
                messagebox.showinfo("Sucesso","Usuário cadastrado!")
                entry_nome.delete(0, tk.END)
            else:
                messagebox.showerror("Erro", resp)
        except Exception as e:
            messagebox.showerror("Erro", str(e))

    tk.Button(frame_principal, text="Salvar", command=salvar_usuario).pack(pady=10)

# --- Lançamento de vales ---
def mostrar_relatorio():
    limpar_frame_principal()
    tk.Label(frame_principal, text="Lançamento de Relatório", font=("Arial", 16)).pack(pady=10)

    tk.Label(frame_principal, text="Data do relatório:").pack()
    entry_data = tk.Entry(frame_principal)
    entry_data.insert(0, date.today().strftime("%Y-%m-%d"))
    entry_data.pack()

    tk.Label(frame_principal, text="Tipo de relatório:").pack()
    tipo_var = tk.StringVar()
    combo_tipo = ttk.Combobox(frame_principal, textvariable=tipo_var)
    combo_tipo['values'] = ["Chapas/Reembolso","Pedágios/Desconto"]
    combo_tipo.pack()

    tk.Label(frame_principal, text="ID Usuário:").pack()
    entry_usuario_id = tk.Entry(frame_principal)
    entry_usuario_id.pack()

    tk.Label(frame_principal, text="Motivo:").pack()
    motivo_var = tk.StringVar()
    combo_motivo = ttk.Combobox(frame_principal, textvariable=motivo_var)
    combo_motivo['values'] = ["Chapa","Reembolso","Pedágios","Desconto","Pagamento de mercadorias","Outros"]
    combo_motivo.pack()

    tk.Label(frame_principal, text="Número da Nota:").pack()
    entry_nota = tk.Entry(frame_principal)
    entry_nota.pack()

    tk.Label(frame_principal, text="Valor:").pack()
    entry_valor = tk.Entry(frame_principal)
    entry_valor.pack()

    vales = []
    tree = ttk.Treeview(frame_principal, columns=("usuario_id","motivo","nota","valor"), show="headings")
    for col in ("usuario_id","motivo","nota","valor"):
        tree.heading(col,text=col.capitalize())
    tree.pack(pady=10,fill="x")

    def lancar_vale():
        usuario_id = entry_usuario_id.get().strip()
        if not usuario_id or not motivo_var.get() or not entry_nota.get() or not entry_valor.get():
            messagebox.showwarning("Atenção","Preencha todos os campos")
            return
        try:
            valor = float(entry_valor.get())
        except:
            messagebox.showerror("Erro","Valor inválido")
            return
        vales.append({"usuario_id":usuario_id,"motivo":motivo_var.get(),"nota":entry_nota.get(),"valor":valor})
        tree.insert("",tk.END,values=(usuario_id,motivo_var.get(),entry_nota.get(),f"{valor:.2f}"))
        entry_usuario_id.delete(0,tk.END)
        entry_nota.delete(0,tk.END)
        entry_valor.delete(0,tk.END)

    def salvar_relatorio():
        if not vales:
            messagebox.showwarning("Atenção","Nenhum vale lançado")
            return
        payload = {"acao":"inserir_relatorio","tipo":tipo_var.get(),"data":entry_data.get(),"vales":vales}
        try:
            r = requests.post(API_URL,json=payload)
            resp = r.json()
            if resp.get("status")=="ok":
                messagebox.showinfo("Sucesso","Relatório salvo!")
                vales.clear()
                tree.delete(*tree.get_children())
            else:
                messagebox.showerror("Erro",resp)
        except Exception as e:
            messagebox.showerror("Erro",str(e))

    tk.Button(frame_principal,text="Lançar Vale",command=lancar_vale).pack(pady=5)
    tk.Button(frame_principal,text="Salvar Relatório",command=salvar_relatorio).pack(pady=5)

# --- Resumo ---
def mostrar_resumo():
    limpar_frame_principal()
    tk.Label(frame_principal,text="Resumo de Relatório",font=("Arial",16)).pack(pady=10)
    tk.Label(frame_principal,text="Data do relatório:").pack()
    entry_data = tk.Entry(frame_principal)
    entry_data.insert(0,date.today().strftime("%Y-%m-%d"))
    entry_data.pack()
    tree = ttk.Treeview(frame_principal,columns=("tipo","total"),show="headings")
    tree.heading("tipo",text="Tipo")
    tree.heading("total",text="Valor Total")
    tree.pack(pady=10,fill="x")

    def carregar_resumo():
        for i in tree.get_children():
            tree.delete(i)
        try:
            r = requests.get(API_URL,params={"acao":"resumo","data":entry_data.get()})
            dados = r.json()
            for row in dados:
                tree.insert("",tk.END,values=(row["tipo"],f"{float(row['total']):.2f}"))
        except Exception as e:
            messagebox.showerror("Erro",str(e))

    tk.Button(frame_principal,text="Carregar Resumo",command=carregar_resumo).pack(pady=5)

# --- Imprimir / Exportar ---
def mostrar_imprimir():
    limpar_frame_principal()
    tk.Label(frame_principal,text="Exportação para Excel",font=("Arial",16)).pack(pady=20)
    def exportar_excel():
        try:
            r = requests.get(API_URL,params={"acao":"resumo_todos"})
            dados = r.json()
            df = pd.DataFrame(dados)
            df.to_excel("resumo_relatorios.xlsx",index=False)
            messagebox.showinfo("Sucesso","Arquivo 'resumo_relatorios.xlsx' gerado!")
        except Exception as e:
            messagebox.showerror("Erro",str(e))
    tk.Button(frame_principal,text="Exportar para Excel",command=exportar_excel).pack(pady=10)

# --- Janela principal ---
root = tk.Tk()
root.title("Painel Tkinter")
root.geometry("1000x700")

# Menu
frame_menu = tk.Frame(root,bg="#4CAF50",height=50)
frame_menu.pack(side="top",fill="x")
tk.Button(frame_menu,text="Cadastro",command=mostrar_cadastro,bg="white").pack(side="left",padx=5,pady=10)
tk.Button(frame_menu,text="Relatório",command=mostrar_relatorio,bg="white").pack(side="left",padx=5,pady=10)
tk.Button(frame_menu,text="Resumo",command=mostrar_resumo,bg="white").pack(side="left",padx=5,pady=10)
tk.Button(frame_menu,text="Imprimir",command=mostrar_imprimir,bg="white").pack(side="left",padx=5,pady=10)

frame_principal = tk.Frame(root)
frame_principal.pack(fill="both",expand=True)

mostrar_relatorio()

root.mainloop()
