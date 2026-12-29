# Compound Design sponsorships

The static Vercel build hides the sponsorship button. The optional Worker build supports a one-time Dodo Payments checkout and displays up to four confirmed sponsors. No payment account, product, credentials or live domain comes with this repository.

## Connect Dodo Payments

When changing a domain you own, set `SPONSOR_ORIGIN` to the new HTTPS origin and optionally set `LEGACY_SITE_ORIGIN` to the previous one. Bind both hosts to the Worker. Pages redirect to the new address while the sponsors API still answers on both hosts. Remove the previous origin after all callbacks and checkouts have expired. An empty configuration enables no redirects or live checkout.

Use a product and merchant account owned by the Compound Design team. Set up a **one-time USD product** with [Pay What You Want](https://docs.dodopayments.com/developer-resources/dynamic-pricing-checkout) enabled. Leave product-level price discounts and purchasing power parity off. The form reads the product minimum when opened and enforces a floor of $5 before codes. At that minimum the presets are $5, $10 and $25. Confirm the offer and selling domain with Dodo under its [merchant policy](https://docs.dodopayments.com/miscellaneous/merchant-acceptance) before accepting real payments.

### Local currencies and discount codes

- Enable [Adaptive Currency](https://docs.dodopayments.com/features/adaptive-currency) in Dodo’s pricing settings and UPI under payment methods. The Worker preselects India and INR for visitors in India. Buyers can edit their country and currency. Dodo decides which methods are eligible for the device and region.
- For [Indian checkout](https://docs.dodopayments.com/features/payment-methods/india), select India, INR and UPI. Buyers can scan the QR code with a UPI app such as Google Pay. Dodo’s [separate Google Pay wallet button](https://docs.dodopayments.com/features/payment-methods/digital-wallets) is unavailable in India.
- Create eligible codes in Dodo and include the Compound Design product if you restrict them. Buyers select **Apply discount code** in the [hosted checkout](https://docs.dodopayments.com/developer-resources/checkout-session) order summary. Dodo calculates the discount, conversion and taxes.

### Webhook and credentials

The domains below are placeholders. Use your own Worker URLs. Create a [webhook](https://docs.dodopayments.com/api-reference/webhooks/create-webhook) in the matching Dodo environment. Subscribe to these events.

- `payment.succeeded`, `payment.failed`, `payment.cancelled`
- `refund.succeeded`
- `dispute.opened`, `dispute.challenged`, `dispute.accepted`, `dispute.expired`, `dispute.lost`, `dispute.cancelled`, `dispute.won`

| Environment | Cloudflare Worker | Webhook URL |
| --- | --- | --- |
| Test | `compound-design-sponsor-preview` | `https://preview.example.org/api/sponsors/webhook` |
| Live | `compound-design-site` | `https://sponsors.example.org/api/sponsors/webhook` |

Create an API key that can read products and payments and create and read checkout sessions. Set the three values as **secrets** under the Worker's Settings → Variables and Secrets, or use Wrangler from `apps/site`. The commands prompt for the values. Keep them out of source control and browser settings.

### Test first

Use the test product ID, test webhook signing secret and test API key, in that order.

```sh
npx wrangler secret put DODO_SPONSOR_PRODUCT_ID -c wrangler.sponsors.jsonc
npx wrangler secret put DODO_PAYMENTS_WEBHOOK_KEY -c wrangler.sponsors.jsonc
npx wrangler secret put DODO_PAYMENTS_API_KEY -c wrangler.sponsors.jsonc
```

Open your deployed preview in two windows. Complete a checkout with a Dodo test payment method. Check that the second window receives the avatar, the payment has `source=compound_design_sponsor` in its metadata, and the webhook delivery succeeded. A full test refund should remove the avatar. Test purchases stay on the test Worker.

### Activate production

Repeat with the corresponding **live** product ID, signing secret and API key. Set the Worker variable SPONSOR_ORIGIN to your exact HTTPS origin without a trailing slash. The live Worker rejects requests without a matching origin. The site and its API must share that origin. Use the sponsors-live build only with the configured Worker. Removing the API key disables checkout and webhook processing.

```sh
npx wrangler secret put DODO_SPONSOR_PRODUCT_ID
npx wrangler secret put DODO_PAYMENTS_WEBHOOK_KEY
npx wrangler secret put DODO_PAYMENTS_API_KEY
```

## How it works

The Worker creates a hosted checkout with one server-selected product and the chosen amount in USD cents. It saves the public profile and private order details in a SQLite Durable Object. Dodo collects billing details. The site strips Dodo’s query parameters on return and checks the order on the server.

The Worker verifies each raw webhook with the Dodo SDK and reads the current payment from Dodo. It checks the order, session, product and quantity. For USD payments without codes it checks the exact amount with or without tax. For converted or discounted totals it checks the original USD amount in the server-set metadata and confirms the succeeded payment ID against the hosted checkout session. A return visit can also verify the payment through Dodo’s API. The browser cannot mark a purchase paid. Replayed deliveries are idempotent. Full refunds and unresolved or lost disputes remove the credit. Won or cancelled disputes restore it when the payment is still valid.

The public feed contains display names, optional handles and a local identifier. Avatars use GitHub first, then [unavatar for X](https://unavatar.io/), then an initial. Compound Design does not save checkout emails or card details. The Worker cleans up abandoned orders and delivery IDs after seven days.

Run `npm run dev` for local test mode. Run `npm run check`, `npm run test` and `npm run build` to verify changes. The integration tests use a local Workers runtime, signed events and an isolated Dodo API fixture. Use `npm run deploy:sponsors` to update the test site and `npm run deploy:worker` for the separate production Worker.
