import { Truck, ShieldCheck, RefreshCw, Headset } from "lucide-react";

const benefits = [
  {
    icon: Truck,
    title: "Delivery across Nigeria",
    text: "Convenient delivery options",
  },
  {
    icon: ShieldCheck,
    title: "Secure checkout",
    text: "Protected payment process",
  },
  {
    icon: RefreshCw,
    title: "Customer care",
    text: "Support when you need it",
  },
  {
    icon: Headset,
    title: "Here to help",
    text: "We're happy to assist",
  },
];

function TrustStrip() {
  return (
    <section className="trust-strip">
      <div className="trust-strip__inner">
        {benefits.map(({ icon: Icon, title, text }) => (
          <div className="trust-strip__item" key={title}>
            <Icon size={23} strokeWidth={1.5} />
            <div>
              <h3>{title}</h3>
              <p>{text}</p>
            </div>
          </div>
        ))}
      </div>
    </section>
  );
}

export default TrustStrip;