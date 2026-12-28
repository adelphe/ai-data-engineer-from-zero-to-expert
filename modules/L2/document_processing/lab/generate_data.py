"""Generate mock data for Lab 2.3: Document Processing."""

import random


def generate_mock_data() -> dict[str, list]:
    """Generate mock documents for testing."""
    random.seed(42)

    html_docs = []
    md_docs = []

    # HTML documents
    for i in range(20):
        html_docs.append({
            "id": f"HTML-{i:04d}",
            "content": f"""
            <html>
            <head><title>Article {i}</title></head>
            <body>
                <nav>Home | Products | About | Contact</nav>
                <h1>NorthPeak Guide: Topic {i}</h1>
                <p>This is the introduction for article {i}.</p>
                <h2>Section One</h2>
                <p>Content for section one about outdoor gear.</p>
                <table>
                    <tr><th>Product</th><th>Price</th></tr>
                    <tr><td>Hiking Boots</td><td>$120</td></tr>
                </table>
                <footer>Copyright © 2024 NorthPeak Outfitters</footer>
            </body>
            </html>
            """,
        })

    # Markdown documents
    for i in range(15):
        md_docs.append({
            "id": f"MD-{i:04d}",
            "content": f"""
# NorthPeak Policy: Topic {i}

Introduction to policy {i}.

## Overview

This policy covers important guidelines.

## Details

| Category | Rule |
|----------|------|
| Returns | 30 days |
| Shipping | Free over $50 |

## Contact

For questions, email support@northpeak.example.com.
            """,
        })

    # Add some near-duplicates
    html_docs.append({
        "id": "HTML-DUP-1",
        "content": """
        <html>
        <body>
            <h1>Return Policy</h1>
            <p>You may return any item within 30 days of purchase.</p>
            <p>Items must be in original condition.</p>
        </body>
        </html>
        """,
    })

    html_docs.append({
        "id": "HTML-DUP-2",
        "content": """
        <html>
        <body>
            <h1>Return Policy</h1>
            <p>You may return any item within 30 days of purchase.</p>
            <p>Items must be in original packaging.</p>
        </body>
        </html>
        """,
    })

    return {
        "html": html_docs,
        "markdown": md_docs,
    }


if __name__ == "__main__":
    data = generate_mock_data()
    print(f"Generated {len(data['html'])} HTML documents")
    print(f"Generated {len(data['markdown'])} Markdown documents")
