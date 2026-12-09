import React from "react";
import ReactDOM from "react-dom/client";

// If your router is exported from App.jsx instead of AppRouter.jsx, 
// change the import below to: import AppRouter from "./App";
import AppRouter from "./routes/AppRouter"; 
import { CartProvider } from "./context/CartContext";

import "./styles/variables.css";
import "./styles/global.css";

ReactDOM.createRoot(
  document.getElementById("root")
).render(
  <React.StrictMode>
    <CartProvider>
      <AppRouter />
    </CartProvider>
  </React.StrictMode>
);