from collections import Counter


def baseline_recomendation(products, clicks, limit=5):
    if not clicks:
        # user baru -> fallback ke semua produk
        return products[:limit]

    # ambil id produk yang diklik
    clicked_product_ids = [click.product_id for click in clicks]

    # filter produk yang diklik
    clicked_products = [p for p in products if p.id in clicked_product_ids]

    if not clicked_products:
        return products[:limit]

    # hitung kategori paling sering diklik
    category_counts = Counter([p.category_id for p in clicked_products])
    most_common_category = category_counts.most_common(1)[0][0]

    # ambil produk dari kategori tersebut
    recommended = [p for p in products if p.category_id ==
                   most_common_category]

    # jika kurang dari limit, tambahkan produk lain
    if len(recommended) < limit:
        additional = [p for p in products if p.category_id !=
                      most_common_category]
        recommended.extend(additional[:limit - len(recommended)])

    return recommended[:limit]
