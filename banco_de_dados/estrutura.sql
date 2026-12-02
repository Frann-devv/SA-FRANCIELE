-- =====================================================
-- ESTRUTURA DO BANCO DE DADOS - PORTAL DO ALUNO (SQLite)
-- Este arquivo é executado automaticamente pelo app.py
-- ao iniciar (CREATE TABLE IF NOT EXISTS não apaga dados).
-- =====================================================

PRAGMA foreign_keys = ON;

-- -----------------------------------------------------
-- Tabela: alunos
-- PK: id
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS alunos (
    id     INTEGER PRIMARY KEY AUTOINCREMENT,
    login  TEXT NOT NULL UNIQUE,
    nome   TEXT NOT NULL,
    senha  TEXT NOT NULL,          -- guardada com hash
    turma  TEXT NOT NULL
);

-- -----------------------------------------------------
-- Tabela: notas
-- PK: id
-- FK: aluno_id -> alunos(id)
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS notas (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    aluno_id  INTEGER NOT NULL,
    materia   TEXT NOT NULL,
    valor     REAL NOT NULL,
    FOREIGN KEY (aluno_id) REFERENCES alunos(id) ON DELETE CASCADE
);

-- -----------------------------------------------------
-- Tabela: faltas
-- PK composta: (aluno_id, materia)
-- FK: aluno_id -> alunos(id)
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS faltas (
    aluno_id    INTEGER NOT NULL,
    materia     TEXT NOT NULL,
    quantidade  INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (aluno_id, materia),
    FOREIGN KEY (aluno_id) REFERENCES alunos(id) ON DELETE CASCADE
);