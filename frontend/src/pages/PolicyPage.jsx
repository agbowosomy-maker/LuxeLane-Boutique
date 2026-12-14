import { Link, useParams } from "react-router-dom";
import "../styles/policy-page.css";

const policies = {
  shipping: {
    label: "DELIVERY INFORMATION",
    title: "Shipping Policy",
    intro:
      "Everything you need to know about how LuxeLane orders are delivered.",
    sections: [
      {
        heading: "Order processing",
        content:
          "Orders are processed after payment has been successfully confirmed. Processing times may vary depending on product availability and order volume.",
      },
      {
        heading: "Delivery options",
        content:
          "Available delivery options and their applicable charges are displayed during checkout. The delivery method selected at checkout will be recorded against your order.",
      },
      {
        heading: "Delivery addresses",
        content:
          "Customers are responsible for providing accurate delivery information. Please contact customer support as soon as possible if an address needs correcting.",
      },
      {
        heading: "Tracking",
        content:
          "Where tracking is available, tracking information will be provided after an order has been dispatched.",
      },
      {
        heading: "Delays",
        content:
          "Delivery estimates are provided as guidance and may change because of courier operations, public holidays or circumstances outside our control.",
      },
    ],
  },

  returns: {
    label: "CUSTOMER CARE",
    title: "Returns & Hygiene Policy",
    intro:
      "Our approach to returns, exchanges and product hygiene.",
    sections: [
      {
        heading: "Return requests",
        content:
          "Customers should submit return requests through their LuxeLane account or the available customer support channels within the return period stated at the time of purchase.",
      },
      {
        heading: "Product condition",
        content:
          "Returned items should be unused, in their original condition and accompanied by relevant packaging and proof of purchase, unless the item is faulty or another legal exception applies.",
      },
      {
        heading: "Beauty and personal-care products",
        content:
          "For hygiene and safety reasons, opened or used beauty and personal-care products may be excluded from change-of-mind returns where permitted by applicable law. This does not remove customers' legal rights regarding faulty, misdescribed or otherwise non-conforming products.",
      },
      {
        heading: "Inspection",
        content:
          "Returned products may be inspected before an exchange or refund is approved.",
      },
      {
        heading: "Refunds",
        content:
          "Approved refunds will be processed through the applicable payment method or another legally permitted method. Processing times may depend on the payment provider.",
      },
    ],
  },

  authenticity: {
    label: "OUR STANDARD",
    title: "Authenticity Policy",
    intro:
      "We are committed to transparent product information and responsible sourcing.",
    sections: [
      {
        heading: "Product information",
        content:
          "Product descriptions, brand details and images are provided to help customers make informed purchasing decisions.",
      },
      {
        heading: "Sourcing",
        content:
          "LuxeLane aims to source products through legitimate suppliers and authorised distribution channels where applicable.",
      },
      {
        heading: "Product differences",
        content:
          "Packaging, product presentation and minor details may change between production batches. Such differences do not necessarily mean a product is inauthentic.",
      },
      {
        heading: "Questions and concerns",
        content:
          "Customers who have concerns about a product should contact our support team with their order reference and relevant information.",
      },
    ],
  },

  privacy: {
    label: "YOUR INFORMATION",
    title: "Privacy Policy",
    intro:
      "How LuxeLane collects, uses and protects customer information.",
    sections: [
      {
        heading: "Information we collect",
        content:
          "We may collect information needed to manage accounts, process orders, provide customer support, deliver products and improve our services.",
      },
      {
        heading: "How information is used",
        content:
          "Information may be used to fulfil purchases, manage payments, communicate order updates, provide requested services and meet legal obligations.",
      },
      {
        heading: "Payment information",
        content:
          "Payments are processed through our payment provider. We do not intend to store customers' full payment-card credentials on LuxeLane systems.",
      },
      {
        heading: "Information sharing",
        content:
          "Information may be shared with service providers who help us operate the store, process payments, deliver orders or provide communications, subject to appropriate safeguards.",
      },
      {
        heading: "Your rights",
        content:
          "Customers may have rights to access, correct, object to or request deletion of certain personal information, subject to applicable law and record-retention requirements.",
      },
      {
        heading: "Contact",
        content:
          "Contact LuxeLane through the published customer support channels for privacy-related questions or requests.",
      },
    ],
  },

  terms: {
    label: "PLEASE READ",
    title: "Terms & Conditions",
    intro:
      "The terms governing access to and purchases from LuxeLane.",
    sections: [
      {
        heading: "Using the store",
        content:
          "Customers agree to provide accurate information and use the store lawfully. Accounts must not be used to impersonate others or interfere with the operation of the service.",
      },
      {
        heading: "Product listings",
        content:
          "Product descriptions, availability and prices may change. We take reasonable steps to ensure listing information is accurate.",
      },
      {
        heading: "Orders and payment",
        content:
          "An order is subject to successful payment verification and acceptance by LuxeLane. An order confirmation does not override a payment failure or a lawful cancellation.",
      },
      {
        heading: "Pricing",
        content:
          "Prices and applicable delivery charges are displayed during the purchase process. The final amount presented at checkout is the amount used for that order.",
      },
      {
        heading: "Intellectual property",
        content:
          "LuxeLane branding, original editorial content, designs and site materials may not be copied or used without permission, except where permitted by law.",
      },
      {
        heading: "Applicable law",
        content:
          "These terms are intended to operate in accordance with applicable laws in Nigeria, including relevant consumer protection and data protection requirements.",
      },
    ],
  },
};

function PolicyPage({ policyOverride }) {
  const { policy: routePolicy } = useParams();
  const policy = policyOverride || routePolicy;
  const page = policies[policy];

  if (!page) {
    return (
      <main className="policy-page">
        <h1>Policy not found</h1>
        <Link to="/">Return to homepage</Link>
      </main>
    );
  }

  return (
    <main className="policy-page">
      <header className="policy-header">
        <span>{page.label}</span>
        <h1>{page.title}</h1>
        <p>{page.intro}</p>
      </header>

      <div className="policy-layout">
        <aside className="policy-navigation">
          <span>OUR POLICIES</span>

          {Object.entries(policies).map(([slug, item]) => (
            <Link
              key={slug}
              to={`/policies/${slug}`}
              className={policy === slug ? "active" : ""}
            >
              {item.title}
            </Link>
          ))}
        </aside>

        <article className="policy-content">
          {page.sections.map((section) => (
            <section key={section.heading}>
              <h2>{section.heading}</h2>
              <p>{section.content}</p>
            </section>
          ))}

          <p className="policy-disclaimer">
            These pages are general store information and should be
            reviewed and approved against LuxeLane's actual business
            practices and applicable legal requirements before launch.
          </p>
        </article>
      </div>
    </main>
  );
}

export default PolicyPage;