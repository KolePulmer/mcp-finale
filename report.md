# Отчет по ДЗ 5

Я нарешал на **8**

## 4. Готовый инструмент на localhost

- `initialize`:

  ```bash
  curl -X POST localhost:8000/mcp \
  -H 'Accept: application/json, text/event-stream' \
  --json '{"jsonrpc":"2.0","id":1,"method":"initialize",
    "params":{"protocolVersion":"2025-03-26","capabilities":{},
    "clientInfo":{"name":"curl","version":"1.0"}}}'
  ```

  ответ:
  ```json
  {"jsonrpc":"2.0","id":1,"result":{"capabilities":{"prompts":{"listChanged":false},"resources":{"listChanged":false,"subscribe":false},"tools":{"listChanged":false}},"protocolVersion":"2025-03-26","serverInfo":{"name":"Клубное расписание","version":"0.1.0"}}}
  ```

- `notifications/initialized`:

  ```bash
  curl -i -X POST localhost:8000/mcp \
    -H 'Accept: application/json, text/event-stream' \
    --json '{"jsonrpc":"2.0","method":"notifications/initialized"}'
  ```

  ответ (запрос повторил уже после запуска сервера в Docker):
  ```http
  HTTP/1.1 202 Accepted
  date: Sun, 20 Dec 2026 12:45:35 GMT
  server: uvicorn
  content-type: application/json
  content-length: 0
  ```

- `tools/list`:

  ```bash
  curl -X POST localhost:8000/mcp \
    -H 'Accept: application/json, text/event-stream' \
    --json '{"jsonrpc":"2.0","id":2,"method":"tools/list"}'
  ```

  ответ:
  ```json
  {
    "jsonrpc": "2.0", "id": 2,
    "result": {
      "tools": [{
        "description": "Проверить связь с сервером",
        "inputSchema": {"properties": {}, "type": "object", "title": "pingArguments"},
        "name": "ping",
        "outputSchema": {
          "properties": {"result": {"title": "Result", "type": "string"}},
          "required": ["result"], "type": "object", "title": "pingOutput"
        }
      }]
    }
  }
  ```

- `tools/call`:

  ```bash
  curl -X POST localhost:8000/mcp \
    -H 'Accept: application/json, text/event-stream' \
    --json '{"jsonrpc":"2.0","id":3,"method":"tools/call",
      "params":{"name":"ping","arguments":{}}}'
  ```

  ответ:
  ```json
  {
    "jsonrpc": "2.0", "id": 3,
    "result": {
      "content": [{"text": "pong", "type": "text"}],
      "isError": false,
      "structuredContent": {"result": "pong"}
    }
  }
  ```

- На что я посмотрел в `inputSchema`, чтобы выбрать аргументы: поле `properties` пустое, значит у функции `ping` нет аргументов, кстати, как-то читал учебник по алгебре - там это называлось 0-арная функция, соответственно поэтому я передал пустой словарь.

## 6. Поиск аудитории на localhost
Так как расписание не меняется, решил тут опробовать новый `frozendict` из Python 3.15 (ведь где если не тут), но побоялся потенциальных ошибок и сделал `try/except` - для стареньких (3.14-) используется обычный dict. Поиск по словарю - это ~O(1), а `frozendict` еще и хэшируемый. Надо же как-то оправдывать потраченные часы на АиСД.

- Вывод тестов:

  ```bash
  python -m unittest discover -s tests -v
  ```

  ```
  test_all_clubs (test_lookup.LookupTests.test_all_clubs) ... ok
  test_lookup_is_case_sensitive (test_lookup.LookupTests.test_lookup_is_case_sensitive) ... ok
  test_unknown_club (test_lookup.LookupTests.test_unknown_club) ... ok
  test_ping (test_ping.PingTests.test_ping) ... ok

  ----------------------------------------------------------------------
  Ran 4 tests in 0.000s

  OK
  ```
- Список инструментов после регистрации поиска:
  ```json
  {
    "jsonrpc": "2.0", "id": 4,
    "result": {
      "tools": [{
        "description": "Проверить связь с сервером",
        "inputSchema": {"properties": {}, "type": "object", "title": "pingArguments"},
        "name": "ping",
        "outputSchema": {
          "properties": {"result": {"title": "Result", "type": "string"}},
          "required": ["result"], "type": "object", "title": "pingOutput"
        }
      }, {
        "description": "Найти аудиторию клуба по точному идентификатору",
        "inputSchema": {
          "properties": {"club_id": {"title": "Club Id", "type": "string"}},
          "required": ["club_id"], "type": "object", "title": "lookup_club_roomArguments"
        },
        "name": "lookup_club_room",
        "outputSchema": {
          "properties": {"result": {"title": "Result", "type": "string"}},
          "required": ["result"], "type": "object", "title": "lookup_club_roomOutput"
        }
      }]
    }
  }
  ```

- Мои вызовы для `orbit` и `ORBIT` и оба результата:

  ```bash
  curl -X POST localhost:8000/mcp \
    -H 'Accept: application/json, text/event-stream' \
    --json '{"jsonrpc":"2.0","id":5,"method":"tools/call",
      "params":{"name":"lookup_club_room","arguments":{"club_id":"orbit"}}}'
  ```

  ответ:
  ```json
  {
    "jsonrpc": "2.0", "id": 5,
    "result": {
      "content": [{"text": "Б-204", "type": "text"}],
      "isError": false,
      "structuredContent": {"result": "Б-204"}
    }
  }
  ```

  ```bash
  curl -X POST localhost:8000/mcp \
    -H 'Accept: application/json, text/event-stream' \
    --json '{"jsonrpc":"2.0","id":6,"method":"tools/call",
      "params":{"name":"lookup_club_room","arguments":{"club_id":"ORBIT"}}}'
  ```

  ответ:
  ```json
  {
    "jsonrpc": "2.0", "id": 6,
    "result": {
      "content": [{"text": "Клуб не найден", "type": "text"}],
      "isError": false,
      "structuredContent": {"result": "Клуб не найден"}
    }
  }
  ```

## 8. Контейнер на ВМ и локальной машине
Я сначала : "Наверняка, я не первый, кто попался на требование про вм, оно ведь есть только в этом файле..или нет.., но ничего страшного; так тяжко и столько времени ушло, что переделывать нереально".
Я в итоге: "всё-таки решил переделать эту часть.
Благо остался Terraform из ДЗ 4, через который восстановил ВМ, сеть, подсеть и группу безопасности. Подключился по SSH, установил Docker и склонировал уже готовый проект с GitHub".

- Мои команды сборки и запуска:

  ```bash
  docker build -t hw5 .
  docker run -d --name hw5-mcp -p 127.0.0.1:8000:8000 hw5
  ```
Всё это мелочи, но почему бы и не проговорить: в Dockerfile указал `--host 0.0.0.0`, значение по умолчанию (`127.0.0.1`) не позволило бы обращаться к серверу с моего Mac через проброшенный порт; а при пробросе порта указал `127.0.0.1`, не знаю, ограничил доступ к серверу на всякий случай, так как другие устройства к нему подключаться не должны.

Изначально хотел использовать Python 3.15 и в Docker, но почему-то возникла ошибка сборки `pydantic_core` (`linker cc not found`). Разбираться усиленно как-то сил нет, поэтому вернулся к пресловутому `python:3.14-slim`, и тут как раз пригодился тот `try/except`.

- Вывод первоначального сеанса на Mac: `docker ps`, список инструментов и вызов поиска с результатом:

  `docker ps`:

  ```
  CONTAINER ID   IMAGE   COMMAND                  CREATED          STATUS          PORTS                      NAMES
  aff68a3eac3a   hw5     "python server.py --…"   14 seconds ago   Up 14 seconds   127.0.0.1:8000->8000/tcp   hw5-mcp
  ```

  `tools/list`:

  ```bash
  curl -X POST localhost:8000/mcp \
    -H 'Accept: application/json, text/event-stream' \
    --json '{"jsonrpc":"2.0","id":7,"method":"tools/list"}'
  ```

  ответ:
  ```json
  {
    "jsonrpc": "2.0", "id": 7,
    "result": {
      "tools": [{
        "description": "Проверить связь с сервером",
        "inputSchema": {"properties": {}, "type": "object", "title": "pingArguments"},
        "name": "ping",
        "outputSchema": {
          "properties": {"result": {"title": "Result", "type": "string"}},
          "required": ["result"], "type": "object", "title": "pingOutput"
        }
      }, {
        "description": "Найти аудиторию клуба по точному идентификатору",
        "inputSchema": {
          "properties": {"club_id": {"title": "Club Id", "type": "string"}},
          "required": ["club_id"], "type": "object", "title": "lookup_club_roomArguments"
        },
        "name": "lookup_club_room",
        "outputSchema": {
          "properties": {"result": {"title": "Result", "type": "string"}},
          "required": ["result"], "type": "object", "title": "lookup_club_roomOutput"
        }
      }]
    }
  }
  ```

  `tools/call`:

  ```bash
  curl -X POST localhost:8000/mcp \
    -H 'Accept: application/json, text/event-stream' \
    --json '{"jsonrpc":"2.0","id":8,"method":"tools/call",
      "params":{"name":"lookup_club_room","arguments":{"club_id":"orbit"}}}'
  ```

  ответ:
  ```json
  {
    "jsonrpc": "2.0", "id": 8,
    "result": {
      "content": [{"text": "Б-204", "type": "text"}],
      "isError": false,
      "structuredContent": {"result": "Б-204"}
    }
  }
  ```


### Повторная проверка на ВМ

```bash
sudo docker build -t hw5 .
sudo docker run -d --name hw5-mcp -p 127.0.0.1:8000:8000 hw5
```

На ВМ оказалась более старая версия `curl`, не поддерживающая `--json`, поэтому учился использовать `-d` и явно указывать `Content-Type: application/json`.

![Запуск и проверка MCP-сервера на ВМ](vm.webp)
