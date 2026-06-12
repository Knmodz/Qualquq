# Telegram Prepaid Card Bot

Bot do Telegram para venda de **cartões pré-pagos virtuais emitidos por instituição
autorizada**. O cliente navega pelo catálogo, faz o pagamento e recebe o código do
cartão diretamente no chat.

> Status: **MVP em modo mock**. O fluxo completo (catálogo → compra → entrega do
> código) funciona ponta a ponta com um provedor de pagamento simulado e estoque
> local. Integração com pagamento real (Pix / Mercado Pago) e com a API da
> instituição emissora são os próximos passos (veja [Roadmap](#roadmap)).

## Funcionalidades

- **Painel inicial** (estilo loja): mostra a Carteira do cliente (ID, Saldo, Pontos,
  Cargo), Suporte, Promoções e banner opcional, com a grade de botões: **Comprar**,
  **Minha Conta**, **Adicionar Saldo**, **Trocas**, **Dono**, **Ferramentas GRÁTIS**.
- **Carteira / saldo**: o cliente adiciona saldo e compra debitando do saldo; ganha
  pontos a cada compra (1 ponto por R$10).
- **Gate de grupo de clientes** (opcional): se `REQUIRED_GROUP_CHAT` estiver configurado,
  o usuário precisa entrar no grupo/canal antes de usar o bot — botão para entrar e
  **Já entrei ✅** que reverifica a participação.
- **Compra**: escolher cartão → **Comprar com saldo** → entrega imediata do código.
  Reserva de código atômica (só sai do estoque ao debitar o saldo).
- Comandos de admin (restritos por `ADMIN_IDS`):
  - `/orders` — últimos pedidos.
  - `/stock` — estoque por produto.
  - `/addstock <product_id> <codigo1> [codigo2 ...]` — adicionar códigos ao estoque.
  - `/addbalance <user_id> <valor_em_reais>` — creditar saldo manualmente.

> O bot vende exclusivamente cartões pré-pagos/gift cards legítimos. Não inclui venda
> de cartões de crédito ou dados de cartão de terceiros.

## Arquitetura

```
bot/
  config.py          # carrega variáveis de ambiente
  money.py           # formatação de valores (centavos -> R$)
  storage.py         # produtos, estoque e pedidos (JSON-backed)
  payments.py        # interface de pagamento + MockPaymentProvider
  ui.py              # textos e teclados inline
  handlers/
    customer.py      # navegação e compra
    admin.py         # pedidos e estoque
  main.py            # wiring + polling
data/
  catalog.json       # catálogo semente (produtos + estoque inicial)
run.py               # python run.py
```

O estoque em tempo de execução é persistido em `data/state.json` e os pedidos em
`data/orders.json` (ambos no `.gitignore`), então o `catalog.json` versionado nunca
é mutado.

## Como rodar localmente

1. Crie o bot no [@BotFather](https://t.me/BotFather) e copie o token.

2. Configure o ambiente:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   cp .env.example .env
   # edite .env: BOT_TOKEN e ADMIN_IDS (seu ID numérico do Telegram)
   ```

   > Descubra seu ID numérico falando com [@userinfobot](https://t.me/userinfobot).

3. Inicie:
   ```bash
   python run.py
   ```

4. No Telegram, abra o seu bot e envie `/start`.

## Variáveis de ambiente

| Variável            | Descrição                                                        |
| ------------------- | ---------------------------------------------------------------- |
| `BOT_TOKEN`         | Token do bot (obrigatório).                                      |
| `ADMIN_IDS`         | IDs numéricos de admin, separados por vírgula.                   |
| `PAYMENT_PROVIDER`  | `mock` (padrão). Provedores reais serão adicionados.            |
| `CURRENCY`          | Moeda exibida (padrão `BRL`).                                    |
| `REQUIRED_GROUP_CHAT` | Grupo/canal obrigatório: `@username` (público) ou id numérico (privado; bot precisa ser admin). Vazio = desativado. |
| `REQUIRED_GROUP_URL`  | Link mostrado no botão "Entrar no grupo".                      |
| `STORE_NAME`        | Nome exibido no topo do painel.                                  |
| `SUPPORT_HANDLE`    | @ do suporte (linha + botão).                                   |
| `OWNER_HANDLE`      | @ do dono (botão).                                              |
| `PROMO_TEXT`        | Texto de promoção no painel.                                    |
| `BANNER_URL`        | URL pública de imagem para o banner do painel (opcional).       |

## Roadmap

- [ ] Integração de pagamento real (Pix via Mercado Pago) com webhook de confirmação.
- [ ] Emissão de cartões sob demanda pela API da instituição autorizada (substituir
      o estoque estático).
- [ ] Banco de dados (SQLite/Postgres) no lugar dos arquivos JSON.
- [ ] Reembolso/cancelamento e histórico de pedidos para o cliente.
- [ ] Verificação de idade/KYC se exigido pela instituição emissora.

## Aviso

Este projeto é uma base técnica. A venda de cartões pré-pagos pode estar sujeita a
regras da instituição emissora e à legislação aplicável (KYC/AML). Garanta a devida
conformidade antes de operar em produção.
