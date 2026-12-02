-- =====================================================
-- CRUD DA ENTIDADE ALUNO - PORTAL DO ALUNO (SQLite)
-- São os mesmos comandos usados pelo app.py
-- (no app, os valores entram como parâmetros "?").
-- =====================================================

-- ---------------------- CREATE ----------------------
-- Cadastro de aluno (a senha real é salva com hash pelo app)
INSERT INTO alunos (login, nome, senha, turma)
VALUES ('joao', 'João Souza', 'HASH_DA_SENHA', 'Turma A');

-- Faltas iniciais de uma matéria do aluno cadastrado
INSERT INTO faltas (aluno_id, materia, quantidade)
VALUES (1, 'Matemática', 0);

-- Lançamento de uma nota
INSERT INTO notas (aluno_id, materia, valor)
VALUES (1, 'Matemática', 8.5);

-- ----------------------- READ -----------------------
-- Listar todos os alunos
SELECT id, login, nome, turma FROM alunos ORDER BY id;

-- Buscar por nome ou usuário
SELECT id, login, nome, turma
FROM alunos
WHERE nome LIKE '%Ana%' OR login LIKE '%Ana%'
ORDER BY id;

-- Buscar um aluno pela chave primária
SELECT * FROM alunos WHERE id = 1;

-- Buscar um aluno pelo login (usado no login)
SELECT * FROM alunos WHERE login = 'ana';

-- Notas e faltas de um aluno (boletim)
SELECT materia, valor FROM notas WHERE aluno_id = 1 ORDER BY id;
SELECT materia, quantidade FROM faltas WHERE aluno_id = 1;

-- ---------------------- UPDATE ----------------------
-- Editar nome e turma
UPDATE alunos SET nome = 'João P. Souza', turma = 'Turma B' WHERE id = 2;

-- Editar nome, turma e senha
UPDATE alunos SET nome = 'João P. Souza', turma = 'Turma B', senha = 'NOVO_HASH' WHERE id = 2;

-- ---------------------- DELETE ----------------------
-- Excluir aluno (notas e faltas são apagadas em cascata)
DELETE FROM alunos WHERE id = 2;