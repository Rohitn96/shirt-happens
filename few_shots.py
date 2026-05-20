"""Few-shot examples that teach the model this schema's query patterns.

Only 5 examples, so they're all included in the prompt (no vector-store
selection needed). Written for SQLite (IFNULL, standard aggregates).
"""

few_shots = [
    {
        "Question": "How many t-shirts do we have left for Makia in extra small size and white color?",
        "SQLQuery": "SELECT COUNT(*) FROM t_shirts WHERE brand = 'Makia' AND size = 'XS' AND color = 'White'",
        "Answer": "There is 1 matching t-shirt in stock.",
    },
    {
        "Question": "How much is the total inventory value for all large size t-shirts?",
        "SQLQuery": "SELECT SUM(price * stock_quantity) AS total_value FROM t_shirts WHERE size = 'L'",
        "Answer": "The total inventory value for all large (L) t-shirts is the summed price times stock.",
    },
    {
        # Fixed: was previously '(- d.pct_discount / 100)' (wrong formula) with a
        # 't_shirt_idWHERE' typo. Correct discounted-revenue formula below.
        "Question": "If we sell all the Makia t-shirts today with discounts applied, how much revenue will the store generate?",
        "SQLQuery": (
            "SELECT SUM(t.price * t.stock_quantity * IFNULL((1 - d.pct_discount / 100), 1)) AS total_revenue "
            "FROM t_shirts t LEFT JOIN discounts d ON t.t_shirt_id = d.t_shirt_id "
            "WHERE t.brand = 'Makia'"
        ),
        "Answer": "It returns the post-discount revenue for all Makia t-shirts.",
    },
    {
        "Question": "If I sell all Dressman and Halti t-shirts on discount, how much revenue will I have?",
        "SQLQuery": (
            "SELECT SUM(t.price * t.stock_quantity * IFNULL((1 - d.pct_discount / 100), 1)) AS total_revenue "
            "FROM t_shirts t LEFT JOIN discounts d ON t.t_shirt_id = d.t_shirt_id "
            "WHERE t.brand IN ('Dressman', 'Halti')"
        ),
        "Answer": "It returns the combined post-discount revenue for Dressman and Halti.",
    },
    {
        "Question": "How many yellow Marimekko t-shirts do we have available?",
        "SQLQuery": "SELECT COUNT(*) FROM t_shirts WHERE brand = 'Marimekko' AND color = 'Yellow'",
        "Answer": "It returns the count of yellow Marimekko t-shirts.",
    },
]
