# raniery-skills

Minhas skills para agentes de código.

## Estrutura

- `skills/`: skills próprias, uma pasta por skill, cada uma com seu `SKILL.md`.
- `_reference/`: skills de terceiros para consulta. Fica fora do git.
- `REFERENCES.md`: links e versões das skills consultadas.

## Instalar

Com Node 22.20 ou mais novo, escolha entre as skills do repositório:

```sh
npx skills add Ranieeery/raniery-skills
```

Para instalar só uma, troque `nome-da-skill` pelo nome dela:

```sh
npx skills add Ranieeery/raniery-skills --skill nome-da-skill
```

Sem Node, copie a pasta da skill para `~/.claude/skills/`.

## Licença

[MIT](LICENSE). Skills adaptadas de terceiros mantêm o crédito e a licença originais.
