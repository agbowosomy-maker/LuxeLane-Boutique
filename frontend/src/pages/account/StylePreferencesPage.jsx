import { useEffect, useState } from "react";
import { accountService } from "../../services/accountService";
import AccountSidebar from "../../components/account/AccountSidebar";

const categories = ["Clothing", "Shoes", "Bags", "Jewellery", "Skincare", "Makeup"];
const sizes = ["XS", "S", "M", "L", "XL", "XXL"];
const colours = ["Black", "White", "Brown", "Beige", "Red", "Blue", "Green"];

export default function StylePreferencesPage() {
  const [profile, setProfile] = useState(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    accountService.getProfile().then((data) => {
      setProfile(data);
      setLoading(false);
    });
  }, []);

  const togglePreference = (field, value) => {
    const list = profile[field] || [];
    const newList = list.includes(value)
      ? list.filter((v) => v !== value)
      : [...list, value];
    setProfile({ ...profile, [field]: newList });
  };

  async function handleSave() {
    setSaving(true);
    try {
      await accountService.updateProfile({
        preferred_categories: profile.preferred_categories,
        preferred_sizes: profile.preferred_sizes,
        preferred_colours: profile.preferred_colours,
      });
      alert("Preferences saved!");
    } finally {
      setSaving(false);
    }
  }

  if (loading) return <div className="account-loading">Loading...</div>;

  return (
    <main className="account-page">
      <div className="account-page__layout">
        <AccountSidebar />
        <section className="account-preferences">
          <h1>Style Preferences</h1>
          <p>Tell us what you love so we can curate your edit.</p>

          <div className="pref-group">
            <h3>Categories</h3>
            <div className="pref-pills">
              {categories.map((c) => (
                <button 
                  key={c} 
                  className={(profile.preferred_categories || []).includes(c) ? "active" : ""}
                  onClick={() => togglePreference("preferred_categories", c)}
                >{c}</button>
              ))}
            </div>
          </div>

          <div className="pref-group">
            <h3>Sizes</h3>
            <div className="pref-pills">
              {sizes.map((s) => (
                <button 
                  key={s} 
                  className={(profile.preferred_sizes || []).includes(s) ? "active" : ""}
                  onClick={() => togglePreference("preferred_sizes", s)}
                >{s}</button>
              ))}
            </div>
          </div>

          <div className="pref-group">
            <h3>Colours</h3>
            <div className="pref-pills">
              {colours.map((c) => (
                <button 
                  key={c} 
                  className={(profile.preferred_colours || []).includes(c) ? "active" : ""}
                  onClick={() => togglePreference("preferred_colours", c)}
                >{c}</button>
              ))}
            </div>
          </div>

          <button className="save-btn" onClick={handleSave} disabled={saving}>
            {saving ? "Saving..." : "Save Preferences"}
          </button>
        </section>
      </div>
    </main>
  );
}