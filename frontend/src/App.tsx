import { useEffect, useState } from "react";
import "./App.scss";

type Product = {
  id: string;
  name: string;
  description?: string;
  price: number;
  brand: string;
  quantity: number;
  category?: string | null;
  category_title?: string | null;
};

type ApiResponse = {
  status: string;
  pagination: {
    current_page: number;
    limit: number;
    total_items: number;
  };
  data: Product[];
};

function App() {
  const [products, setProducts] = useState<Product[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const productCount = products.length;

  useEffect(() => {
    const fetchProducts = async () => {
      try {
        setLoading(true);
        setError(null);

        const response = await fetch(
          "/api/products/?limit=6&sort_by=-updated_at",
        );

        if (!response.ok) {
          throw new Error(`API error: ${response.status}`);
        }

        const payload: ApiResponse = await response.json();
        console.log("Week 6 API Response Payload:", payload);

        setProducts(payload.data || []);
      } catch (err) {
        const message =
          err instanceof Error ? err.message : "Failed to fetch products";
        console.error("Week 6 Fetch Error:", message);
        setError(message);
      } finally {
        setLoading(false);
      }
    };

    fetchProducts();
  }, []);

  return (
    <main className="product-page">
      <header className="page-header">
        <h1>Interneers Lab - Product Page</h1>
        <p>Week 6 Task 1-3: HTML tile, styled, with live API data.</p>
      </header>

      <section
        className="product-section"
        aria-labelledby="product-section-title"
      >
        <h2 id="product-section-title">Product Information</h2>
        <p className="section-summary">
          {loading
            ? "Loading the full product list from the backend..."
            : `${productCount} product${productCount === 1 ? "" : "s"} loaded from the API.`}
        </p>

        {loading && (
          <div className="loading-state">
            <p>Loading products from backend API...</p>
            <p className="hint">
              (Open Dev Tools Console to see the API response payload)
            </p>
          </div>
        )}

        {error && (
          <div className="error-state">
            <p>
              <strong>Error:</strong> {error}
            </p>
            <p className="hint">
              Make sure the Django backend is running on localhost:8000
            </p>
          </div>
        )}

        {!loading && !error && productCount === 0 && (
          <div className="empty-state">
            <p>No products found.</p>
          </div>
        )}

        {!loading && !error && productCount > 0 && (
          <div className="product-grid">
            {products.map((product, index) => (
              <article
                className="product-tile product-tile--dynamic"
                key={product.id}
                data-product-id={product.id}
                style={{ animationDelay: `${index * 90}ms` }}
              >
                <header className="product-tile-header">
                  <div>
                    <p className="tile-kicker">Product #{index + 1}</p>
                    <h3>{product.name}</h3>
                  </div>
                  <p className="product-brand">Brand: {product.brand}</p>
                </header>

                <p className="product-description">
                  {product.description || "No description available."}
                </p>

                <dl className="product-details product-details--definition">
                  <div>
                    <dt>Price</dt>
                    <dd>${product.price.toFixed(2)}</dd>
                  </div>
                  <div>
                    <dt>Quantity</dt>
                    <dd>{product.quantity}</dd>
                  </div>
                  <div>
                    <dt>Category</dt>
                    <dd>{product.category_title || "Unassigned"}</dd>
                  </div>
                  <div>
                    <dt>Product ID</dt>
                    <dd>{product.id}</dd>
                  </div>
                </dl>

                <footer className="product-tile-footer">
                  <p>
                    Live API data rendered as HTML article, header, description,
                    definition list, and footer.
                  </p>
                </footer>
              </article>
            ))}
          </div>
        )}
      </section>
    </main>
  );
}

export default App;
