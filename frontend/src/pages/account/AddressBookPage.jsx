import { useEffect, useState } from "react";
import { Trash2, Edit2, CheckCircle } from "lucide-react";
import { accountService } from "../../services/accountService";
import AccountSidebar from "../../components/account/AccountSidebar";
import "../../styles/account-addresses.css";

export default function AddressBookPage() {
  const [addresses, setAddresses] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  
  // Form state
  const [isEditing, setIsEditing] = useState(false);
  const [formData, setFormData] = useState({
    id: null,
    address_type: "HOME",
    state: "",
    city: "",
    street_address: "",
    landmark: "",
    is_default: false,
  });

  useEffect(() => {
    loadAddresses();
  }, []);

  async function loadAddresses() {
    try {
      const data = await accountService.getAddresses();
      setAddresses(data.results ?? data);
    } catch {
      setError("Could not load your address book.");
    } finally {
      setLoading(false);
    }
  }

  function handleEdit(address) {
    setFormData(address);
    setIsEditing(true);
  }

  function handleNew() {
    setFormData({
      id: null,
      address_type: "HOME",
      state: "",
      city: "",
      street_address: "",
      landmark: "",
      is_default: addresses.length === 0, // Make default if it's the first address
    });
    setIsEditing(true);
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");

    try {
      if (formData.id) {
        await accountService.updateAddress(formData.id, formData);
      } else {
        await accountService.addAddress(formData);
      }
      setIsEditing(false);
      loadAddresses();
    } catch {
      setError("Failed to save address. Please check the fields.");
    }
  }

  async function handleDelete(id) {
    if (!window.confirm("Are you sure you want to delete this address?")) return;
    try {
      await accountService.deleteAddress(id);
      loadAddresses();
    } catch {
      setError("Failed to delete address.");
    }
  }

  async function handleSetDefault(id) {
    try {
      await accountService.setDefaultAddress(id);
      loadAddresses();
    } catch {
      setError("Failed to set default address.");
    }
  }

  if (loading) return <div className="account-loading">Loading address book...</div>;

  return (
    <main className="account-page">
      <div className="account-page__layout">
        <AccountSidebar />
        
        <section className="account-addresses">
          <div className="account-addresses__heading">
            <span>YOUR DETAILS</span>
            <h1>Address Book</h1>
            <p>Manage your delivery addresses.</p>
          </div>

          {error && <div className="account-error">{error}</div>}

          {!isEditing ? (
            <>
              <button className="btn-primary" onClick={handleNew}>
                + Add New Address
              </button>

              <div className="address-grid">
                {addresses.length === 0 ? (
                  <p>No addresses saved yet.</p>
                ) : (
                  addresses.map((addr) => (
                    <div key={addr.id} className={`address-card ${addr.is_default ? "is-default" : ""}`}>
                      {addr.is_default && (
                        <span className="default-badge"><CheckCircle size={14} /> Default</span>
                      )}
                      <h3>{addr.address_type}</h3>
                      <p>{addr.street_address}</p>
                      <p>{addr.city}, {addr.state}</p>
                      {addr.landmark && <p className="landmark">Near: {addr.landmark}</p>}
                      
                      <div className="address-actions">
                        <button onClick={() => handleEdit(addr)}><Edit2 size={16} /> Edit</button>
                        <button onClick={() => handleDelete(addr.id)} className="text-danger"><Trash2 size={16} /> Delete</button>
                        {!addr.is_default && (
                          <button onClick={() => handleSetDefault(addr.id)}>Set as Default</button>
                        )}
                      </div>
                    </div>
                  ))
                )}
              </div>
            </>
          ) : (
            <form className="address-form" onSubmit={handleSubmit}>
              <h2>{formData.id ? "Edit Address" : "New Address"}</h2>
              
              <label>Address Type</label>
              <select 
                value={formData.address_type} 
                onChange={(e) => setFormData({ ...formData, address_type: e.target.value })}
              >
                <option value="HOME">Home</option>
                <option value="WORK">Work</option>
                <option value="OTHER">Other</option>
              </select>

              <label>Street Address</label>
              <input 
                required 
                value={formData.street_address} 
                onChange={(e) => setFormData({ ...formData, street_address: e.target.value })} 
              />

              <label>City</label>
              <input 
                required 
                value={formData.city} 
                onChange={(e) => setFormData({ ...formData, city: e.target.value })} 
              />

              <label>State</label>
              <input 
                required 
                value={formData.state} 
                onChange={(e) => setFormData({ ...formData, state: e.target.value })} 
              />

              <label>Landmark (Optional)</label>
              <input 
                value={formData.landmark} 
                onChange={(e) => setFormData({ ...formData, landmark: e.target.value })} 
              />

              <label className="checkbox-label">
                <input 
                  type="checkbox" 
                  checked={formData.is_default} 
                  onChange={(e) => setFormData({ ...formData, is_default: e.target.checked })} 
                />
                Set as default delivery address
              </label>

              <div className="form-actions">
                <button type="submit" className="btn-primary">Save Address</button>
                <button type="button" className="btn-secondary" onClick={() => setIsEditing(false)}>Cancel</button>
              </div>
            </form>
          )}
        </section>
      </div>
    </main>
  );
}