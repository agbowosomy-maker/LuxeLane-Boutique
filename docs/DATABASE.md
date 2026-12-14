
# LuxeLane Boutique — Database Documentation

## Overview

LuxeLane Boutique uses PostgreSQL as its relational database.

The database is organised around the application's major business domains.

## Main Models

| Domain | Main Models |
|---|---|
| Accounts | User, LoyaltyAccount |
| Catalogue | Brand, Category, Product, ProductImage, ProductVariant |
| Cart | Cart, CartItem, AbandonedCartLog |
| Wishlist | Wishlist |
| Stock | BackInStockAlert, InventoryAdjustment |
| Promotions | Coupon, CouponRedemption |
| Orders | Order, OrderItem |
| Payments | Payment |
| Returns | ReturnRequest |
| Reviews | Review |
| Consultations | Consultation |
| Editorial | EditorialPost |
| Notifications | Notification and related records, where implemented |

## Important Relationships

- A category can contain multiple products.
- A brand can be associated with multiple products.
- A product can have multiple images.
- A product can have multiple variants.
- A customer can have a cart containing multiple cart items.
- An order can contain multiple order items.
- An order can have associated payment records.
- A customer can submit product reviews.
- A customer can submit return requests for eligible orders.

## Data Integrity

The application should enforce:

- Unique external product identifiers where applicable.
- Non-negative inventory quantities.
- Valid product and variant relationships.
- Valid order and payment statuses.
- Purchase-time price snapshots.
- Appropriate foreign-key relationships.
- Transaction-safe inventory updates.

## Order Price Snapshots

Order items preserve the price at the time of purchase.

This prevents historical order totals from changing when a product's current catalogue price changes.

## Payment Integrity

Payment status is verified by the backend.

A customer-facing payment callback does not independently establish successful payment.

## Entity Relationship Diagram

The following is a simplified conceptual representation:

```mermaid
erDiagram
    USER ||--o{ CART : owns
    USER ||--o{ ORDER : places
    USER ||--o{ REVIEW : writes

    BRAND ||--o{ PRODUCT : supplies
    CATEGORY ||--o{ PRODUCT : categorises

    PRODUCT ||--o{ PRODUCT_IMAGE : has
    PRODUCT ||--o{ PRODUCT_VARIANT : offers

    CART ||--o{ CART_ITEM : contains
    PRODUCT ||--o{ CART_ITEM : references

    ORDER ||--o{ ORDER_ITEM : contains
    PRODUCT ||--o{ ORDER_ITEM : references

    ORDER ||--o{ PAYMENT : has
    PRODUCT ||--o{ REVIEW : receives
```

This diagram is conceptual. The actual Django model relationships and field names should be checked against the project's models before presenting it as an exact database schema.
