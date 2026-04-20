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

        {!loading && !error && products.length === 0 && (
          <div className="empty-state">
            <p>No products found.</p>
          </div>
        )}

        {!loading &&
          !error &&
          products.map((product) => (
            <article
              className="product-tile"
              key={product.id}
              data-product-id={product.id}
            >
              <header className="product-tile-header">
                <h3>{product.name}</h3>
                <p className="product-brand">Brand: {product.brand}</p>
              </header>

              <p className="product-description">
                {product.description || "No description available."}
              </p>

              <ul className="product-details">
                <li>Price: ${product.price.toFixed(2)}</li>
                <li>Quantity: {product.quantity}</li>
                <li>Category: {product.category_title || "Unassigned"}</li>
              </ul>

              <footer className="product-tile-footer">
                <p>Product ID: {product.id}</p>
              </footer>
            </article>
          ))}
      </section>
    </main>
  );
}

export default App;
