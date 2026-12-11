# Diagrams (view on GitHub, in VS Code with a Mermaid extension, or at mermaid.live)

## 1. Use cases
```mermaid
flowchart LR
 K[Shopkeeper] --> A(Log in) & B(Manage products) & C(Add customer) & D(Record sale) & E(Record payment) & F(Import old ledger)
 O[Operator] --> G(Back up) & H(Restore) & I(Deploy and smoke test)
```

## 2. Package and layers (architecture)
```mermaid
flowchart TB
 subgraph Presentation
  T["templates: base, home, login"]
 end
 subgraph Web
  APP["app.py: routes and error handlers"]
  SEC["security.py: same_token, LoginThrottle"]
 end
 subgraph Domain
  SVC["services.py: Shop facade"]
  VAL["validation.py: ShopError, checks"]
  IMP["importer.py: CSV parsing"]
 end
 DB[("SQLite: shop.db, schema.sql")]
 T --> APP
 APP --> SEC
 APP --> SVC
 APP --> VAL
 IMP --> VAL
 IMP --> SVC
 SVC --> VAL
 SVC --> DB
```

## 3. Design class diagram (refined for implementation)
```mermaid
classDiagram
 class Shop{
  -path: str
  +query(sql, args) list
  +health() bool
  +login(username, password) bool
  +change_password(username, new_password) None
  +add_product(name, price, stock) None
  +update_product(product_id, price, stock) None
  +delete_product(product_id) None
  +add_customer(name, phone) None
  +sell(product_id, qty, customer_id, on_credit) None
  +debt(customer_id) int
  +customers_with_debt() list
  +pay(customer_id, amount) None
  +import_opening_debts(rows) None
  -_connect() Connection
  -_transaction(work) object
  -_write(sql, args, on_integrity_error, on_missing) None
 }
 class ShopError
 class LoginThrottle{
  -limit: int
  -lock_seconds: int
  +blocked(username) bool
  +failed(username) None
  +succeeded(username) None
 }
 Exception <|-- ShopError
 Shop ..> ShopError : raises
 LoginThrottle ..> Shop : used beside
```
Module-level functions (not classes): `validation.positive`, `whole_number`, `required`, `password_ok`; `security.same_token`; `importer.parse_ledger`, `import_ledger`. `app.create_app` builds the Flask app and owns one `Shop` and one `LoginThrottle`.

## 4. Credit sale (design level sequence, with failure paths)
```mermaid
sequenceDiagram
 actor Shopkeeper
 participant App as app.action
 participant Shop
 participant DB as SQLite
 Shopkeeper->>App: POST sale (token, product, qty, customer, credit)
 App->>App: check login and CSRF token
 App->>Shop: sell(product, qty, customer, True)
 Shop->>Shop: check qty and customer for credit
 Shop->>DB: BEGIN IMMEDIATE
 Shop->>DB: UPDATE stock where stock is enough
 alt no row changed
  Shop->>DB: ROLLBACK
  Shop-->>App: ShopError not enough stock
 else stock reduced
  Shop->>DB: INSERT sale
  Shop->>DB: COMMIT
  Shop-->>App: ok
 end
 Note over Shop,DB: Database locked: wait, retry up to 3 times, then ShopError busy
 App-->>Shopkeeper: redirect with message
```

## 5. Activity: sale
```mermaid
flowchart TD
 A[Enter sale] --> B{Input valid?}
 B -- No --> X[Show error]
 B -- Yes --> C{Credit sale without customer?}
 C -- Yes --> X
 C -- No --> D{Enough stock?}
 D -- No --> X
 D -- Yes --> E[Save sale and reduce stock in one transaction]
 E --> F[Show Saved]
```

## 6. State: a customer's debt
```mermaid
stateDiagram-v2
 [*] --> NoDebt
 NoDebt --> Owing : credit sale or opening debt
 Owing --> Owing : part payment
 Owing --> NoDebt : payment equals debt
```
A payment above the debt is refused, so the state never goes below NoDebt.

## 7. Data model
```mermaid
erDiagram
 PRODUCTS ||--o{ SALES : sold_in
 CUSTOMERS |o--o{ SALES : buys
 CUSTOMERS ||--o{ PAYMENTS : makes
 CUSTOMERS ||--o| OPENING_DEBTS : brought_forward
 PRODUCTS {
  int id PK
  text name UK
  int price
  int stock
 }
 CUSTOMERS {
  int id PK
  text name
  text phone UK
 }
 SALES {
  int id PK
  int product_id FK
  int customer_id FK
  int qty
  int total
  int on_credit
 }
 PAYMENTS {
  int id PK
  int customer_id FK
  int amount
 }
 OPENING_DEBTS {
  int customer_id PK
  int amount
 }
```

## 8. Deployment
```mermaid
flowchart LR
 U[Shopkeeper browser] -- HTTPS --> W["Web host: wsgi.py"]
 W --> A[Flask app]
 A --> D[("shop.db outside code folder")]
 B[Daily backup job] --> D
 B --> S[("backups: 14 verified copies")]
 O[Operator] -- smoke_test.py --> W
```
