# Week 3 – Backend Architecture & MongoDB Integration

## Overview

This week focuses on refactoring the backend into a layered architecture and introducing persistent storage using MongoDB.

---

## Architecture

The application now follows a clean layered structure:

* **Controller Layer** – Handles HTTP requests/responses
* **Service Layer** – Contains business logic
* **Repository Layer** – Handles database operations
* **Model Layer** – MongoDB schema using MongoEngine

---

## Features Implemented

### Core Features

* Refactored from in-memory storage to MongoDB
* Introduced Service and Repository layers
* Implemented Product CRUD APIs with persistence

### Advanced Features

* **Pagination (DB-level)** using skip & limit
* **Filtering** by category and brand
* **Sorting** (e.g., by price, updated_at)
* **Audit Fields**

  * `created_at`
  * `updated_at`
* **Recent Products Filter**

  * Fetch products updated in the last 24 hours

---

## API Examples

### Create Product

`POST /api/products/create/`

### List Products

`GET /api/products/?page=1&limit=10`

### Filter Products

`GET /api/products/?category=Electronics&brand=Apple`

### Sort Products

`GET /api/products/?sort_by=-price`

### Recent Products

`GET /api/products/?recent=true`

---

## Key Improvements from Week 2

* Replaced in-memory storage with persistent database
* Introduced scalable architecture
* Optimized API performance with DB-level queries

---

## Tech Stack

* Django REST Framework
* MongoDB
* MongoEngine

---

## Notes

* `updated_at` is updated on every product modification
* Pagination is handled at database level for efficiency
