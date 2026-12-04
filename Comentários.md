# Devolutiva formativa — B4 da SA

**Estudante:** Franciele  
**Turma:** Rio Negrinho — Tarde  
**Unidade Curricular:** Programação de Aplicativos  
**Projeto:** Portal do estudante  
**Atividade:** Banco de dados e operações CRUD  
**Referência da revisão:** 02/12/2026  
**Arquivo analisado:** `codigo/app.py`

## O que você já conseguiu desenvolver

Franciele, na etapa anterior, seu portal utilizava JSON para armazenar informações escolares.

A versão atual apresenta SQLite integrado à aplicação Flask, separando os dados dos estudantes, suas notas e suas faltas.

Essa mudança melhora a organização das informações e facilita a realização de consultas específicas.

Pontos positivos identificados:

- Utilização de tabelas relacionadas.
- Cadastro, consulta, edição e exclusão de estudantes.
- Persistência das notas e faltas.
- Utilização de hash de senhas.
- Organização das conexões com o banco.
- Utilização de consultas parametrizadas.
- Verificação de registros existentes.
- Implementação de funcionalidades administrativas.

## Comparação com a devolutiva anterior

### 1. Persistência dos registros — ATENDIDO

As informações passaram a ser armazenadas no SQLite.

### 2. Proteção das senhas — EVOLUÇÃO IDENTIFICADA

Foram incorporadas funções apropriadas para geração e verificação de hash.

### 3. Gerenciamento dos estudantes — ATENDIDO NO CÓDIGO

As quatro operações CRUD estão presentes.

## O que precisa ser corrigido

### 4. Conferir a exclusão de registros relacionados

Quando um estudante é excluído, podem existir notas e faltas associadas ao seu identificador.

O código indica que esses registros devem ser excluídos em cascata.

**Como melhorar:** verificar se as chaves estrangeiras estão habilitadas nas conexões e testar o comportamento esperado.

O SQLite exige atenção especial à ativação das restrições de chave estrangeira.

### 5. Diferenciar informações demonstrativas dos registros reais

O portal pode possuir estudantes de exemplo criados durante a inicialização.

Esses dados não devem ser confundidos com registros cadastrados posteriormente.

**Como melhorar:** documentar o procedimento de criação dos dados iniciais e utilizar exclusivamente informações fictícias.

### 6. Proteger as funcionalidades administrativas

A edição e exclusão de estudantes não devem estar disponíveis para qualquer usuário autenticado.

Confira se o servidor valida as permissões antes de executar as operações.

## Testes recomendados

| Teste | Resultado esperado |
|---|---|
| Cadastrar um estudante fictício | O registro aparece na consulta |
| Alterar nome e turma | As alterações permanecem armazenadas |
| Cadastrar notas e faltas | Os registros ficam associados ao estudante correto |
| Excluir estudante de teste | O banco mantém a integridade dos relacionamentos |
| Tentar acessar funções administrativas sem autorização | A operação é impedida |
| Reiniciar a aplicação | As informações permanecem disponíveis |

## Prioridades para a próxima versão

- [ ] Testar a integridade das chaves estrangeiras.
- [ ] Conferir as permissões administrativas.
- [ ] Documentar os dados de demonstração.
- [ ] Registrar os resultados dos testes.
- [ ] Atualizar o README.

## Mensagem final

Franciele, a organização do banco em diferentes entidades foi uma evolução importante para o portal.

Na apresentação, procure explicar como as notas e faltas são associadas a um estudante sem precisar repetir todas as informações pessoais em cada registro.

Esse relacionamento é um dos principais conceitos trabalhados na atividade.
