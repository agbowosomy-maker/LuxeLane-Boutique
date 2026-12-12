import { useEffect, useState } from "react";
import editorialService from "../services/editorialService";
import "../styles/faq.css";

const groups = [
  { value: "", label: "All questions" },
  { value: "SHOPPING", label: "Shopping" },
  { value: "ORDERS", label: "Orders" },
  { value: "DELIVERY", label: "Delivery" },
  { value: "RETURNS", label: "Returns" },
  { value: "BEAUTY", label: "Beauty" },
  { value: "ACCOUNT", label: "Account" },
];

function FAQPage() {
  const [faqs, setFaqs] = useState([]);
  const [group, setGroup] = useState("");
  const [openId, setOpenId] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;

    async function loadFAQs() {
      setLoading(true);

      try {
        const data = await editorialService.getFAQs(group);

        if (active) setFaqs(data.results || data);
      } finally {
        if (active) setLoading(false);
      }
    }

    loadFAQs();

    return () => {
      active = false;
    };
  }, [group]);

  return (
    <main className="faq-page">
      <header className="faq-header">
        <span>WE'RE HERE TO HELP</span>
        <h1>Frequently asked questions</h1>
        <p>Find answers to common questions about shopping with LuxeLane.</p>
      </header>

      <div className="faq-filters">
        {groups.map((item) => (
          <button
            key={item.value}
            className={group === item.value ? "active" : ""}
            onClick={() => {
              setGroup(item.value);
              setOpenId(null);
            }}
          >
            {item.label}
          </button>
        ))}
      </div>

      {loading ? (
        <p>Loading questions...</p>
      ) : faqs.length === 0 ? (
        <p>No questions are available in this category yet.</p>
      ) : (
        <div className="faq-list">
          {faqs.map((faq) => (
            <article className="faq-item" key={faq.id}>
              <button
                type="button"
                aria-expanded={openId === faq.id}
                onClick={() =>
                  setOpenId(openId === faq.id ? null : faq.id)
                }
              >
                <span>{faq.question}</span>
                <span>{openId === faq.id ? "−" : "+"}</span>
              </button>

              {openId === faq.id && (
                <p>{faq.answer}</p>
              )}
            </article>
          ))}
        </div>
      )}
    </main>
  );
}

export default FAQPage;