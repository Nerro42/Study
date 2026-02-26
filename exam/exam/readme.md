# Структура проекта
```
.\
├── __init__.py \
├── commands.py \
├── main.py \
├── metrics.py \
├── readme.md \
├── schemas.py \
├── tests \
│   ├── __init__.py \
│   └── unit \
│       ├── __init__.py \
│       ├── test_command_bus.py \
│       ├── test_commands.py \
│       ├── test_decorators.py \
│       └── test_metrics.py \
└── wrappers.py 

3 directories, 13 files
```
# Использование декораторов
В файле wrappers.py два декоратора 
@validated отвечает за типизацию поступающих данных до начала бизнес логики
@instrumented_timed отвечает за подсчет времени и откидывания метрик

# Использованные инварианты python 
```
    ABC Protocol	Command(ABC)	commands.py
    Type hints	Полная типизация	Все файлы
    Modularity	Разделение по файлам	metrics.py, schemas.py
    EAFP	ctx.setdefault()	commands.py
    DRY	Декораторы	wrappers.py
```

# Использование
! pip install -r requiremets.txt
! python main.py
! pytest tests/unit -svv