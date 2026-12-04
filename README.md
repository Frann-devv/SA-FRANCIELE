# 🎓 Portal do Aluno — Sistema de Gestão Escolar

Aplicação web desenvolvida em **Python (Flask)** e **SQLite** para gerenciamento de alunos, consulta de boletins escolares, controle de faltas e visualização de quadro de horários por turma.

---

## 🛠️ Tecnologias

* **Python 3** + **Flask** — back-end e rotas da aplicação
* **SQLite** (módulo `sqlite3`) — banco de dados com persistência em arquivo
* **Werkzeug Security** — criptografia (hash) de senhas
* **HTML5 + CSS3** — interface do usuário

---

## 📋 Funcionalidades

* **Autenticação e Cadastro:** Sistema de login com senhas criptografadas (`Werkzeug Security`) e auto-cadastro de novos alunos com validação de dados.
* **Boletim Escolar:** Cálculo automático de médias por matéria, listagem de notas individuais e contagem de faltas por disciplina e no total.
* **Quadro de Horários:** Exibição dinâmica da grade semanal de aulas de acordo com a turma vinculada ao aluno (**Turma A** ou **Turma B**).
* **CRUD Completo de Alunos:** Listagem com barra de busca (por nome ou usuário), cadastro, edição de perfil/senha e exclusão de registros (com remoção em cascata de notas e faltas).
* **Inspeção de Esquema:** Leitura dinâmica da estrutura das tabelas e chaves primárias diretamente do banco SQLite.

---

## 🗂️ Estrutura de Pastas Esperada

O código localiza automaticamente os diretórios do banco de dados e da interface. Para que o sistema funcione corretamente, organize os arquivos da seguinte forma:

```text
projeto_portal_aluno/
│
├── app.py                     # Arquivo principal da aplicação Flask
│
├── banco_de_dados/
│   ├── estrutura.sql          # Script SQL de criação das tabelas (alunos, notas, faltas)
│   ├── crud.sql               # Comandos SQL de cadastro, consulta, edição e exclusão
│   └── portal_aluno.db        # Gerado automaticamente na primeira execução
│
└── interface/                 # (Ou 'templates/' e 'static/')
    ├── index.html             # Tela de login, cadastro e painel principal do aluno
    ├── alunos.html            # Tela de listagem e gerenciamento (CRUD)
    ├── editar_aluno.html      # Formulário de edição de aluno
    └── style.css              # Folha de estilos da aplicação
```

---

## 🗄️ Banco de Dados

O banco é um arquivo SQLite (`portal_aluno.db`) criado automaticamente na primeira execução a partir do script `banco_de_dados/estrutura.sql`.

| Tabela   | Descrição                                              |
|----------|--------------------------------------------------------|
| `alunos` | Dados de cadastro, usuário, senha (hash) e turma       |
| `notas`  | Notas de cada aluno por disciplina                     |
| `faltas` | Faltas de cada aluno por disciplina                    |

* Todas as tabelas possuem **chave primária**.
* `notas` e `faltas` são vinculadas ao aluno por **chave estrangeira**; ao excluir um aluno, seus registros nessas tabelas também são removidos (**exclusão em cascata**).
* Os dados **persistem** após reiniciar a aplicação.

---

## ⚙️ Instalação e Execução

### Pré-requisitos

* Python 3.8 ou superior
* `pip` instalado

### Passo a passo

1. **Acesse a pasta do projeto:**

   ```bash
   cd projeto_portal_aluno
   ```

2. **(Opcional) Crie e ative um ambiente virtual:**

   ```bash
   python -m venv venv

   # Windows
   venv\Scripts\activate

   # Linux / macOS
   source venv/bin/activate
   ```

3. **Instale as dependências:**

   ```bash
   pip install flask
   ```

   > O `Werkzeug` é instalado automaticamente junto com o Flask.

4. **Execute a aplicação:**

   ```bash
   python app.py
   ```

5. **Abra no navegador:**

   ```
   http://127.0.0.1:5000
   ```

Na primeira execução, o arquivo `portal_aluno.db` será gerado dentro de `banco_de_dados/`.

---

## 🚀 Como Usar

1. Na tela inicial, **cadastre-se** como novo aluno (informando nome, usuário, senha e turma) ou faça **login** com uma conta existente.
2. No painel do aluno, consulte o **boletim** (notas, médias e faltas) e o **quadro de horários** da sua turma.
3. Na tela de **alunos**, pesquise por nome ou usuário, edite perfis/senhas ou exclua registros.

---

## 🔒 Segurança

* Senhas nunca são armazenadas em texto puro: utilizam `generate_password_hash` e `check_password_hash` do Werkzeug.
* Consultas ao banco utilizam parâmetros (`?`) para evitar **SQL Injection**.

---

## 👥 Autores

Projeto acadêmico desenvolvido em grupo.

---

## 📄 Licença

Uso educacional.