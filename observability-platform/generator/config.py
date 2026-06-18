"""
generator/config.py
--------------------
Static configuration for the synthetic log generator.
Lists every service, host, endpoint, and version used across scenarios.
"""

from typing import List

# ---------------------------------------------------------------------------
# Services
# ---------------------------------------------------------------------------
SERVICES: List[str] = [
    "user-service",
    "auth-service",
    "payment-service",
    "order-service",
    "inventory-service",
    "notification-service",
    "api-gateway",
]

# ---------------------------------------------------------------------------
# Hosts
# ---------------------------------------------------------------------------
HOSTS: List[str] = [
    "server-1",
    "server-2",
    "server-3",
    "server-4",
    "server-5",
]

# ---------------------------------------------------------------------------
# Versions (semver strings used in deployment events)
# ---------------------------------------------------------------------------
VERSIONS: List[str] = [
    "1.3.0",
    "1.4.0",
    "1.4.1",
    "1.5.0",
    "1.5.1",
    "1.6.0",
]

# ---------------------------------------------------------------------------
# Endpoints per service
# ---------------------------------------------------------------------------
ENDPOINTS: dict = {
    "user-service":         ["/api/users", "/api/users/profile", "/api/users/settings"],
    "auth-service":         ["/api/auth/login", "/api/auth/logout", "/api/auth/refresh"],
    "payment-service":      ["/api/payments/charge", "/api/payments/refund", "/api/payments/history"],
    "order-service":        ["/api/orders", "/api/orders/create", "/api/orders/status"],
    "inventory-service":    ["/api/inventory/check", "/api/inventory/update"],
    "notification-service": ["/api/notifications/send", "/api/notifications/status"],
    "api-gateway":          ["/health", "/metrics", "/api"],
}

# ---------------------------------------------------------------------------
# Normal traffic messages
# ---------------------------------------------------------------------------
NORMAL_MESSAGES: dict = {
    "user-service": [
        "User {uid} logged in successfully",
        "User {uid} profile fetched",
        "User {uid} settings updated",
        "Session refreshed for user {uid}",
    ],
    "auth-service": [
        "Token validated for user {uid}",
        "Login attempt for user {uid}",
        "Logout successful for user {uid}",
        "Refresh token issued for user {uid}",
    ],
    "payment-service": [
        "Payment of ${amount} processed for order {oid}",
        "Refund of ${amount} issued to user {uid}",
        "Payment intent created for user {uid}",
    ],
    "order-service": [
        "Order {oid} created successfully",
        "Order {oid} status updated to SHIPPED",
        "Order {oid} confirmed for user {uid}",
    ],
    "inventory-service": [
        "Stock checked for SKU-{sku}",
        "Inventory updated for SKU-{sku}: qty={qty}",
    ],
    "notification-service": [
        "Email notification sent to user {uid}",
        "Push notification delivered to user {uid}",
    ],
    "api-gateway": [
        "Request routed to {service}",
        "Health check passed",
        "Rate limit check passed for user {uid}",
    ],
}
