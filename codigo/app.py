import os
import re
import time
import sqlite3
from flask import (
    Flask, render_template, request, redirect, url_for,
    session, flash, g, abort,
)
from werkzeug.security import generate_password_hash, check_password_hash

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CANDIDATAS_BANCO = [
    os.path.join(BASE_DIR, "banco_de_dados"),
    os.path.abspath(os.path.join(BASE_DIR, "..", "banco_de_dados")),
]
PASTA_BANCO = next(
    (pasta for pasta in CANDIDATAS_BANCO
     if os.path.exists(os.path.join(pasta, "estrutura.sql"))),
    CANDIDATAS_BANCO[0],
)
ARQUIVO_ESTRUTURA = os.path.join(PASTA_BANCO, "estrutura.sql")
ARQUIVO_BANCO = os.path.join(PASTA_BANCO, "portal_aluno.db")

CANDIDATAS_TEMPLATE = [
    os.path.join(BASE_DIR, "interface"),
    os.path.abspath(os.path.join(BASE_DIR, "..", "interface")),
    os.path.join(BASE_DIR, "templates"),
]
TEMPLATE_DIR = next(
    (pasta for pasta in CANDIDATAS_TEMPLATE
     if os.path.exists(os.path.join(pasta, "index.html"))),
    CANDIDATAS_TEMPLATE[-1],
)

CANDIDATAS_STATIC = [
    os.path.join(BASE_DIR, "static"),
    TEMPLATE_DIR,
]
STATIC_DIR = next(
    (pasta for pasta in CANDIDATAS_STATIC
     if os.path.exists(os.path.join(pasta, "style.css"))),
    CANDIDATAS_STATIC[0],
)

app = Flask(__name__, template_folder=TEMPLATE_DIR, static_folder=STATIC_DIR)
# Chave secreta forte e configurações de segurança de sessão
app.secret_key = os.environ.get("SECRET_KEY", os.urandom(24))
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
)

# =========================================
# DADOS BASE
# =========================================

materias_base = [
    "Matemática", "História", "L.Portuguesa", "L.E.Inglês",
    "ED.Física", "Biologia", "Artes", "L.E.Espanhol",
    "Filosofia", "Física", "Geografia", "Química", "Sociologia",
]

turmas = {
    "Turma A": {
        "Segunda-Feira": ["Matemática", "Sociologia", "Matemática", "Geografia", "História", "ED.Física"],
        "Terça-Feira": ["L.E.Espanhol", "Sociologia", "L.E.Inglês", "Filosofia", "L.E.Inglês", "Geografia"],
        "Quarta-Feira": ["Física", "Artes", "L.Portuguesa", "L.Portuguesa", "ED.Física", "Química"],
        "Quinta-Feira": ["Biologia", "Geografia", "L.Portuguesa", "História", "Matemática", "L.Portuguesa"],
        "Sexta-Feira": ["Química", "Matemática", "Física", "L.Portuguesa", "Biologia", "Biologia"],
    },
    "Turma B": {
        "Segunda-Feira": ["L.Portuguesa", "L.Portuguesa", "Física", "Química", "Artes", "Filosofia"],
        "Terça-Feira": ["Matemática", "Matemática", "Biologia", "História", "Geografia", "ED.Física"],
        "Quarta-Feira": ["L.E.Inglês", "Sociologia", "Matemática", "Química", "Biologia", "História"],
        "Quinta-Feira": ["Geografia", "Física", "L.E.Espanhol", "L.Portuguesa", "ED.Física", "Sociologia"],
        "Sexta-Feira": ["Filosofia", "Artes", "Matemática", "L.Portuguesa", "Física", "Geografia"],
    },
}

ALUNO_INICIAL = {
    "login": "ana",
    "nome": "Ana Silva",
    "senha": "1234",
    "turma": "Turma A",
    "notas": {
        "Matemática": [8.5, 8.0, 0.0],
        "História": [9.0, 9.0, 10.0],
        "L.Portuguesa": [10.0, 8.0, 7.0],
        "L.E.Inglês": [6.0, 8.5, 7.0],
        "ED.Física": [7.0, 9.5, 8.0],
        "Biologia": [4.0, 10.0, 7.0],
        "Artes": [],
        "L.E.Espanhol": [9.5, 10.0, 7.0],
        "Filosofia": [9.5, 10.0, 7.5],
        "Física": [8.0, 6.0, 10.0],
        "Geografia": [10.0, 10.0, 10.0],
        "Química": [7.0, 8.5, 10.0],
        "Sociologia": [8.0, 6.0, 7.0],
    },
    "faltas": {
        "Matemática": 4, "História": 2, "L.Portuguesa": 1, "L.E.Inglês": 4,
        "ED.Física": 3, "Biologia": 2, "Artes": 0, "L.E.Espanhol": 1,
        "Filosofia": 0, "Física": 2, "Geografia": 3, "Química": 1, "Sociologia": 2,
    },
}


# =========================================
# CLASSE ALUNO
# =========================================

class Aluno:
    def __init__(self, nome, senha, turma, notas, faltas, quadro_horarios,
                 id=None, login=None):
        self.id = id
        self.login = login
        self.nome = nome
        self.senha = senha
        self.turma = turma
        self.notas = notas
        self.faltas = faltas
        self.quadro_horarios = quadro_horarios

    def calcular_media(self, materia):
        notas_materia = self.notas.get(materia, [])
        if not notas_materia:
            return None
        return sum(notas_materia) / len(notas_materia)

    def obter_faltas_materia(self, materia):
        return self.faltas.get(materia, 0)

    def calcular_total_faltas(self):
        return sum(self.faltas.values())

    def obter_materias(self):
        return list(dict.fromkeys(list(self.notas.keys()) + list(self.faltas.keys())))


# =========================================
# BANCO DE DADOS (SQLite)
# =========================================

def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(ARQUIVO_BANCO)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def fechar_db(_erro):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def inicializar_banco():
    db = get_db()
    if os.path.exists(ARQUIVO_ESTRUTURA):
        with open(ARQUIVO_ESTRUTURA, "r", encoding="utf-8") as arquivo:
            db.executescript(arquivo.read())
    else:
        db.executescript("""
            CREATE TABLE IF NOT EXISTS alunos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                login TEXT UNIQUE NOT NULL,
                nome TEXT NOT NULL,
                senha TEXT NOT NULL,
                turma TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS notas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                aluno_id INTEGER NOT NULL,
                materia TEXT NOT NULL,
                valor REAL NOT NULL,
                FOREIGN KEY (aluno_id) REFERENCES alunos(id) ON DELETE CASCADE
            );
            CREATE TABLE IF NOT EXISTS faltas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                aluno_id INTEGER NOT NULL,
                materia TEXT NOT NULL,
                quantidade INTEGER NOT NULL DEFAULT 0,
                FOREIGN KEY (aluno_id) REFERENCES alunos(id) ON DELETE CASCADE
            );
        """)
    total = db.execute("SELECT COUNT(*) FROM alunos").fetchone()[0]
    if total == 0:
        criar_aluno(
            ALUNO_INICIAL["login"], ALUNO_INICIAL["nome"], ALUNO_INICIAL["senha"],
            ALUNO_INICIAL["turma"], ALUNO_INICIAL["notas"], ALUNO_INICIAL["faltas"],
        )


def criar_aluno(login, nome, senha, turma, notas=None, faltas=None):
    db = get_db()
    cursor = db.execute(
        "INSERT INTO alunos (login, nome, senha, turma) VALUES (?, ?, ?, ?)",
        (login, nome, generate_password_hash(senha), turma),
    )
    aluno_id = cursor.lastrowid

    notas = notas or {}
    faltas = faltas or {}
    for materia in materias_base:
        db.execute(
            "INSERT INTO faltas (aluno_id, materia, quantidade) VALUES (?, ?, ?)",
            (aluno_id, materia, faltas.get(materia, 0)),
        )
    for materia, lista in notas.items():
        for valor in lista:
            db.execute(
                "INSERT INTO notas (aluno_id, materia, valor) VALUES (?, ?, ?)",
                (aluno_id, materia, float(valor)),
            )
    db.commit()
    return aluno_id


def montar_aluno(linha):
    db = get_db()
    notas = {materia: [] for materia in materias_base}
    faltas = {materia: 0 for materia in materias_base}

    for n in db.execute(
        "SELECT materia, valor FROM notas WHERE aluno_id = ? ORDER BY id", (linha["id"],)
    ):
        notas.setdefault(n["materia"], []).append(n["valor"])

    for f in db.execute(
        "SELECT materia, quantidade FROM faltas WHERE aluno_id = ?", (linha["id"],)
    ):
        faltas[f["materia"]] = f["quantidade"]

    return Aluno(
        id=linha["id"],
        login=linha["login"],
        nome=linha["nome"],
        senha=linha["senha"],
        turma=linha["turma"],
        notas=notas,
        faltas=faltas,
        quadro_horarios=turmas.get(linha["turma"], {}),
    )


def buscar_aluno_por_login(login):
    linha = get_db().execute("SELECT * FROM alunos WHERE login = ?", (login,)).fetchone()
    return montar_aluno(linha) if linha else None


def buscar_aluno_por_id(aluno_id):
    linha = get_db().execute("SELECT * FROM alunos WHERE id = ?", (aluno_id,)).fetchone()
    return montar_aluno(linha) if linha else None


def listar_alunos(busca=""):
    db = get_db()
    if busca:
        termo = f"%{busca}%"
        return db.execute(
            "SELECT id, login, nome, turma FROM alunos "
            "WHERE nome LIKE ? OR login LIKE ? ORDER BY id",
            (termo, termo),
        ).fetchall()
    return db.execute("SELECT id, login, nome, turma FROM alunos ORDER BY id").fetchall()


def obter_esquema():
    db = get_db()
    tabelas = db.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
    ).fetchall()
    esquema = {}
    for t in tabelas:
        colunas = db.execute(f"PRAGMA table_info({t['name']})").fetchall()
        esquema[t["name"]] = [
            {"nome": c["name"], "tipo": c["type"], "pk": c["pk"] > 0} for c in colunas
        ]
    return esquema


def atualizar_aluno(aluno_id, nome, turma, nova_senha=""):
    db = get_db()
    if nova_senha:
        db.execute(
            "UPDATE alunos SET nome = ?, turma = ?, senha = ? WHERE id = ?",
            (nome, turma, generate_password_hash(nova_senha), aluno_id),
        )
    else:
        db.execute(
            "UPDATE alunos SET nome = ?, turma = ? WHERE id = ?",
            (nome, turma, aluno_id),
        )
    db.commit()


def excluir_aluno(aluno_id):
    db = get_db()
    db.execute("DELETE FROM alunos WHERE id = ?", (aluno_id,))
    db.commit()


# =========================================
# VALIDAÇÕES E SEGURANÇA
# =========================================

def validar_nome_turma(nome, turma):
    if not nome:
        return "O nome não pode ficar em branco."
    if not re.fullmatch(r"[A-Za-zÀ-ÖØ-öø-ÿ\s]+", nome):
        return "O nome completo deve conter apenas letras (sem números ou símbolos)."
    if turma not in turmas:
        return "Turma inválida."
    return None


def validar_cadastro(nome, login, senha, turma):
    erro = validar_nome_turma(nome, turma)
    if erro:
        return erro
    if not login or not re.fullmatch(r"[a-zA-ZÀ-ÖØ-öø-ÿ]+", login):
        return "O nome de usuário deve conter somente letras, sem números ou espaços (ex: maria)."
    if get_db().execute("SELECT 1 FROM alunos WHERE login = ?", (login,)).fetchone():
        return "Este usuário já está cadastrado!"
    if not senha or not re.fullmatch(r"\d{4,}", senha):
        return "A senha deve conter somente números com no mínimo 4 dígitos (ex: 1234)."
    return None


with app.app_context():
    inicializar_banco()


# =========================================
# ROTAS
# =========================================

def obter_aluno_logado():
    login = session.get("usuario")
    return buscar_aluno_por_login(login) if login else None


@app.route("/", methods=["GET", "POST"])
def index():
    erro = None
    sucesso = None
    aba_ativa = "login"

    if request.method == "POST":
        acao = request.form.get("acao")

        if acao == "login":
            aba_ativa = "login"
            agora = time.time()
            bloqueado_ate = session.get("bloqueado_ate", 0)

            if agora < bloqueado_ate:
                restante = int(bloqueado_ate - agora)
                erro = f"Muitas tentativas incorretas. Aguarde {restante}s para tentar novamente."
            else:
                login_usuario = request.form.get("usuario", "").strip().lower()
                senha = request.form.get("senha", "").strip()
                aluno = buscar_aluno_por_login(login_usuario)

                if aluno and check_password_hash(aluno.senha, senha):
                    session.clear()
                    session["usuario"] = login_usuario
                    return redirect(url_for("index"))
                else:
                    tentativas = session.get("tentativas_login", 0) + 1
                    session["tentativas_login"] = tentativas
                    if tentativas >= 5:
                        session["bloqueado_ate"] = agora + 300  # 5 minutos
                        session["tentativas_login"] = 0
                        erro = "Conta bloqueada por 5 minutos devido a 5 tentativas falhas."
                    else:
                        erro = f"Usuário ou senha incorretos! (Tentativa {tentativas} de 5)"

        elif acao == "cadastro":
            aba_ativa = "cadastro"
            nome_completo = request.form.get("nome", "").strip()
            login = request.form.get("novo_usuario", "").strip().lower()
            senha = request.form.get("nova_senha", "").strip()
            turma_selecionada = request.form.get("turma", "")

            erro = validar_cadastro(nome_completo, login, senha, turma_selecionada)
            if not erro:
                criar_aluno(login, nome_completo, senha, turma_selecionada)
                sucesso = f"Aluno '{nome_completo}' cadastrado! Agora faça login com '{login}'."
                aba_ativa = "login"

        elif acao == "recuperar":
            aba_ativa = "recuperar"
            login_rec = request.form.get("rec_usuario", "").strip().lower()
            nome_rec = request.form.get("rec_nome", "").strip().lower()
            nova_senha = request.form.get("rec_nova_senha", "").strip()
            confirmar_senha = request.form.get("rec_confirmar_senha", "").strip()

            aluno_rec = buscar_aluno_por_login(login_rec)
            if not aluno_rec or aluno_rec.nome.strip().lower() != nome_rec:
                erro = "Usuário ou nome completo não conferem com nossos registros."
            elif not nova_senha or not re.fullmatch(r"\d{4,}", nova_senha):
                erro = "A nova senha deve conter somente números (mínimo 4 dígitos)."
            elif nova_senha != confirmar_senha:
                erro = "A confirmação de senha não confere."
            else:
                atualizar_aluno(aluno_rec.id, aluno_rec.nome, aluno_rec.turma, nova_senha)
                session.pop("tentativas_login", None)
                session.pop("bloqueado_ate", None)
                sucesso = "Senha redefinida com sucesso! Faça login com sua nova senha."
                aba_ativa = "login"

    aluno = obter_aluno_logado()
    boletim = []
    total_faltas = 0

    if aluno:
        total_faltas = aluno.calcular_total_faltas()
        for materia in aluno.obter_materias():
            media = aluno.calcular_media(materia)
            faltas = aluno.obter_faltas_materia(materia)
            notas_lista = aluno.notas.get(materia, [])
            notas_formatadas = [f"{float(n):.1f}" for n in notas_lista]

            boletim.append({
                "materia": materia,
                "notas": notas_formatadas,
                "media_num": media,
                "media": f"{media:.2f}" if media is not None else "Sem notas",
                "faltas": faltas,
            })

    return render_template(
        "index.html",
        aluno=aluno,
        turmas=list(turmas.keys()),
        boletim=boletim,
        total_faltas=total_faltas,
        erro=erro,
        sucesso=sucesso,
        aba_ativa=aba_ativa,
    )


@app.route("/sair")
def sair():
    session.clear()
    return redirect(url_for("index"))


# ---------- CRUD DE ALUNOS ----------

@app.route("/alunos")
def listar_alunos_rota():
    aluno = obter_aluno_logado()
    if not aluno:
        return redirect(url_for("index"))

    busca = request.args.get("q", "").strip()
    return render_template(
        "alunos.html",
        aluno=aluno,
        alunos=listar_alunos(busca),
        busca=busca,
        turmas=list(turmas.keys()),
        esquema=obter_esquema(),
    )


@app.route("/alunos/novo", methods=["POST"])
def novo_aluno():
    if not obter_aluno_logado():
        return redirect(url_for("index"))

    nome = request.form.get("nome", "").strip()
    login = request.form.get("login", "").strip().lower()
    senha = request.form.get("senha", "").strip()
    turma = request.form.get("turma", "")

    erro = validar_cadastro(nome, login, senha, turma)
    if erro:
        flash(erro, "erro")
    else:
        criar_aluno(login, nome, senha, turma)
        flash(f"Aluno '{nome}' cadastrado com sucesso.", "sucesso")
    return redirect(url_for("listar_alunos_rota"))


@app.route("/alunos/<int:aluno_id>/editar", methods=["GET", "POST"])
def editar_aluno(aluno_id):
    logado = obter_aluno_logado()
    if not logado:
        return redirect(url_for("index"))

    alvo = buscar_aluno_por_id(aluno_id)
    if not alvo:
        abort(404)

    if request.method == "POST":
        nome = request.form.get("nome", "").strip()
        turma = request.form.get("turma", "")
        nova_senha = request.form.get("senha", "").strip()

        erro = validar_nome_turma(nome, turma)
        if not erro and nova_senha and not re.fullmatch(r"\d{4,}", nova_senha):
            erro = "A senha deve conter apenas números (mínimo 4 dígitos)."

        if erro:
            flash(erro, "erro")
        else:
            atualizar_aluno(aluno_id, nome, turma, nova_senha)
            flash("Aluno atualizado com sucesso.", "sucesso")
            return redirect(url_for("listar_alunos_rota"))

    return render_template(
        "editar_aluno.html",
        aluno=logado,
        alvo=alvo,
        turmas=list(turmas.keys()),
    )


@app.route("/alunos/<int:aluno_id>/excluir", methods=["POST"])
def excluir_aluno_rota(aluno_id):
    logado = obter_aluno_logado()
    if not logado:
        return redirect(url_for("index"))

    alvo = buscar_aluno_por_id(aluno_id)
    if not alvo:
        abort(404)

    excluir_aluno(aluno_id)
    if alvo.id == logado.id:
        session.clear()
        return redirect(url_for("index"))

    flash(f"Aluno '{alvo.nome}' excluído.", "sucesso")
    return redirect(url_for("listar_alunos_rota"))


if __name__ == "__main__":
    app.run(debug=True)