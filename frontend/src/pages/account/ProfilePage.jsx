import { useEffect, useState } from "react";
import { accountService } from "../../services/accountService";
import AccountSidebar from "../../components/account/AccountSidebar";

export default function ProfilePage() {
  const [profile, setProfile] = useState(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState({ type: "", text: "" });

  useEffect(() => {
    accountService.getProfile().then((data) => {
      setProfile(data);
      setLoading(false);
    }).catch(() => setLoading(false));
  }, []);

  async function handleSubmit(e) {
    e.preventDefault();
    setSaving(true);
    setMessage({ type: "", text: "" });

    try {
      const updated = await accountService.updateProfile({
        first_name: profile.first_name,
        last_name: profile.last_name,
      });
      setProfile(updated);
      setMessage({ type: "success", text: "Profile updated successfully." });
    } catch {
      setMessage({ type: "error", text: "Could not update profile." });
    } finally {
      setSaving(false);
    }
  }

  if (loading || !profile) return <div className="account-loading">Loading...</div>;

  return (
    <main className="account-page">
      <div className="account-page__layout">
        <AccountSidebar />
        <section className="account-form-section">
          <h1>Personal Details</h1>
          {message.text && <div className={`alert ${message.type}`}>{message.text}</div>}
          
          <form onSubmit={handleSubmit} className="account-form">
            <label>First Name</label>
            <input 
              value={profile.first_name || ""} 
              onChange={(e) => setProfile({ ...profile, first_name: e.target.value })} 
            />
            
            <label>Last Name</label>
            <input 
              value={profile.last_name || ""} 
              onChange={(e) => setProfile({ ...profile, last_name: e.target.value })} 
            />

            <label>Email Address</label>
            <input value={profile.email} disabled />

            <button type="submit" disabled={saving}>{saving ? "Saving..." : "Save Changes"}</button>
          </form>
        </section>
      </div>
    </main>
  );
}