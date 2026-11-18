# Claude Orchestra

Пайплайн «тема → идея → эксперименты → статья», который целиком выполняет Claude Code.
Основан на [PaperOrchestra](../paper-orchestra) от Google, но **работает без LLM API и без ключей**.
Всех агентов играет Claude Code: каждая стадия оформлена как скилл, а рецензент и скаут литературы
вынесены в субагенты. Литература берётся из OpenAlex и arXiv (без ключей), свежие работы ищутся через WebSearch.

## Как пользоваться
Открой Claude Code **в этой папке** (`cd research_ideas/claude-orchestra && claude`), иначе проектные
скиллы и CLAUDE.md не подхватятся. Дальше:

```
/po-new  <тема своими словами>     # создаёт projects/<slug>, уточняет ограничения
/po-ideate                          # скан литературы → 3–5 идей с проверкой новизны → ты выбираешь
/po-plan                            # claims → эксперименты, бейзлайны, метрики, бюджет на 4090
   … ты гоняешь эксперименты (с моей помощью в твоём репо), кладёшь выходы в projects/<slug>/results/
/po-log                             # results → experimental_log.md (единственный источник чисел)
/po-outline                         # план статьи (outline.json)
/po-lit                             # проверенная библиография + Introduction и Related Work
/po-figures                         # графики (matplotlib) и диаграммы (TikZ)
/po-write                           # остальные разделы
/po-review                          # независимое ревью (субагент видит только PDF)
/po-refine                          # доработка по ревью с откатом, если оценка упала
/po-polish                          # лимит страниц, вёрстка, вычитка → final_paper.pdf
/po-status                          # где мы и что дальше
```
Писать можно и по-человечески («вот результаты в ~/lerobot/.../seeds», «предложи идеи»): скиллы
срабатывают по смыслу. Если результаты уже есть, начинай с `/po-new`, указав это, и переходи сразу к `/po-log`.

## Отличия от оригинала
| PaperOrchestra | здесь |
|---|---|
| Gemini/OpenAI API, ключи | Claude Code, ключей нет |
| Старт с готовых идеи и логов | Старт с темы: идеи, план экспериментов, затем статья |
| Google Search grounding + S2 | `tools/lit.py`: OpenAlex/arXiv/S2 + WebSearch, каждая ссылка сверяется с реальным индексом |
| Image-модель для диаграмм | TikZ или бриф, по которому фигуру делаешь ты |
| Просьбы ревьюера о новых экспериментах игнорируются | Попадают в `reviews/todo_experiments.md`, решаешь ты |
| «Never state a limitation» | Ограничения пишутся честно |
| Числа контролирует только промпт | Плюс `check_tex.py` сверяет каждое число в статье с логом |

## Что где
- `CLAUDE.md`: правила и карта стадий для Claude (жёсткие правила про числа и цитаты).
- `.claude/skills/po-*`: стадии. `.claude/agents/`: `paper-reviewer` и `lit-scout`.
- `tools/`: `lit.py` (поиск, проверка, bib), `compile.sh`, `check_tex.py`, `new_project.sh`,
  `py` и `plot_style.py` (фигуры).
- `templates/`: `arxiv` (по умолчанию), `cvpr2025`, `iclr2025`, `ieee-conf` (ICRA/IROS/RA-L).
- `projects/<slug>/`: всё по одной статье, состояние в `STATUS.md`.

## Окружение
- LaTeX: `pdflatex` и `bibtex` из системного TeX Live, страницы рендерятся через `pdftoppm`.
- Python для `tools/lit.py` и `check_tex.py`: обычный `python3` с `requests`.
- Фигуры: `tools/py` ищет Python с matplotlib (`$PO_PYTHON`, затем base, затем env `lerobot`).
  Отдельное окружение: `conda create -n po python=3.11 matplotlib numpy pandas requests`.
- Ключ Semantic Scholar необязателен (`export SEMANTIC_SCHOLAR_API_KEY=...`). Без него S2 часто отвечает 429,
  поэтому основной источник OpenAlex.

## Чтобы реже подтверждать команды
Можно добавить в `.claude/settings.json` (решение за тобой, сам я его не создавал):
```json
{ "permissions": { "allow": [
  "Bash(python3 tools/lit.py:*)", "Bash(python3 tools/check_tex.py:*)",
  "Bash(bash tools/compile.sh:*)", "Bash(bash tools/new_project.sh:*)",
  "Bash(pdftotext:*)", "Bash(pdftoppm:*)", "Bash(pdfinfo:*)"
] } }
```

## Ограничения
- Проверка новизны в `/po-ideate` покрывает только индексируемую литературу. Это гипотеза, а не гарантия.
- Рецензент — та же модель, что и автор. Его оценка шумная, ценнее конкретные замечания;
  перед сабмитом полезно `/po-review` с 3 рецензентами и живой читатель.
- Числа в статье проверяются эвристически: `check_tex` показывает каждое число, которого нет в логе,
  но разности и средние сверяются вручную.
