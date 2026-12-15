import React, { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import { useWishlist } from '../context/WishlistContext';
import { orderApi, digitalApi, authApi, productApi } from '../services/api';
import { Order, DownloadItem, DigitalLicense, Product } from '../types';
import { Button } from '../components/ui/Button';
import { Input } from '../components/ui/Input';
import { ProductCard } from '../components/product/ProductCard';
import { useToast } from '../context/ToastContext';
import {
  Package,
  DownloadCloud,
  Heart,
  MapPin,
  User,
  Key,
  Truck,
  Copy,
  Check,
  ExternalLink,
  Plus,
  Trash2,
} from 'lucide-react';

interface AccountPageProps {
  initialTab?: string;
  onNavigate: (page: string, params?: Record<string, string>) => void;
}

export const AccountPage: React.FC<AccountPageProps> = ({ initialTab = 'orders', onNavigate }) => {
  const { user, logout, refreshUser } = useAuth();
  const { wishlistIds } = useWishlist();
  const { showToast } = useToast();

  const [activeTab, setActiveTab] = useState(initialTab);
  const [orders, setOrders] = useState<Order[]>([]);
  const [downloads, setDownloads] = useState<DownloadItem[]>([]);
  const [licenses, setLicenses] = useState<DigitalLicense[]>([]);
  const [wishlistProducts, setWishlistProducts] = useState<Product[]>([]);
  const [isLoading, setIsLoading] = useState(true);

  // Address Modal form state
  const [isAddingAddress, setIsAddingAddress] = useState(false);
  const [newAddrFullName, setNewAddrFullName] = useState('');
  const [newAddrPhone, setNewAddrPhone] = useState('');
  const [newAddrLine1, setNewAddrLine1] = useState('');
  const [newAddrCity, setNewAddrCity] = useState('');
  const [newAddrState, setNewAddrState] = useState('');
  const [newAddrPin, setNewAddrPin] = useState('');

  // Profile Edit state
  const [firstName, setFirstName] = useState(user?.firstName || '');
  const [lastName, setLastName] = useState(user?.lastName || '');
  const [phone, setPhone] = useState(user?.profile?.phone || '');
  const [isSavingProfile, setIsSavingProfile] = useState(false);

  useEffect(() => {
    if (initialTab) setActiveTab(initialTab);
  }, [initialTab]);

  useEffect(() => {
    async function loadAccountData() {
      setIsLoading(true);
      try {
        const [ordersRes, digitalRes] = await Promise.all([
          orderApi.getMyOrders(),
          digitalApi.getMyDownloads(),
        ]);

        if (ordersRes.data.success) {
          setOrders(ordersRes.data.data);
        }
        if (digitalRes.data.success) {
          setDownloads(digitalRes.data.data.downloads || []);
          setLicenses(digitalRes.data.data.licenses || []);
        }

        // Load wishlist products if any
        if (wishlistIds.length > 0) {
          const prodRes = await productApi.getProducts({ limit: 50 });
          if (prodRes.data.success) {
            setWishlistProducts(
              prodRes.data.data.products.filter((p: Product) => wishlistIds.includes(p.id))
            );
          }
        }
      } catch (err) {
        console.error('Failed to load customer account feeds:', err);
      } finally {
        setIsLoading(false);
      }
    }

    if (user) {
      loadAccountData();
    }
  }, [user, wishlistIds]);

  if (!user) {
    return (
      <div className="max-w-xl mx-auto px-4 py-20 text-center">
        <h2 className="text-xl font-bold text-slate-900 mb-2">Sign In Required</h2>
        <p className="text-xs text-slate-500 mb-6">Please sign in to view your account dashboard.</p>
        <Button variant="primary" onClick={() => onNavigate('login')}>
          Sign In
        </Button>
      </div>
    );
  }

  const handleCopyKey = (key: string) => {
    navigator.clipboard.writeText(key);
    showToast('License key copied to clipboard');
  };

  const handleSaveProfile = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSavingProfile(true);
    try {
      const res = await authApi.updateProfile({ firstName, lastName, phone });
      if (res.data.success) {
        showToast('Profile updated successfully');
        await refreshUser();
      }
    } catch (err: any) {
      showToast(err.response?.data?.message || 'Failed to update profile', 'error');
    } finally {
      setIsSavingProfile(false);
    }
  };

  const handleAddAddress = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const res = await authApi.addAddress({
        fullName: newAddrFullName,
        phone: newAddrPhone,
        addressLine1: newAddrLine1,
        city: newAddrCity,
        state: newAddrState,
        postalCode: newAddrPin,
        country: 'India',
        isDefault: true,
      });
      if (res.data.success) {
        showToast('Address saved');
        setIsAddingAddress(false);
        await refreshUser();
      }
    } catch (err: any) {
      showToast(err.response?.data?.message || 'Failed to save address', 'error');
    }
  };

  const handleDeleteAddress = async (id: string) => {
    try {
      await authApi.deleteAddress(id);
      showToast('Address removed');
      await refreshUser();
    } catch (err) {
      showToast('Failed to delete address', 'error');
    }
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-8">
      {/* User Header Profile Card */}
      <div className="bg-white rounded-2xl border border-slate-200 p-6 flex flex-col sm:flex-row sm:items-center justify-between gap-4 shadow-subtle">
        <div className="flex items-center gap-4">
          <div className="w-14 h-14 rounded-full bg-slate-900 text-white flex items-center justify-center text-lg font-bold">
            {user.firstName[0]}
          </div>
          <div>
            <h1 className="text-xl font-bold text-slate-900">
              {user.firstName} {user.lastName}
            </h1>
            <p className="text-xs text-slate-500">{user.email}</p>
            <p className="text-[11px] text-slate-400 mt-0.5">
              Member since {new Date().getFullYear()} • Verified Buyer
            </p>
          </div>
        </div>

        <Button variant="outline" size="sm" onClick={logout}>
          Sign Out
        </Button>
      </div>

      {/* Tabs Navigation */}
      <div className="flex border-b border-slate-200 gap-6 overflow-x-auto text-xs font-semibold">
        <button
          onClick={() => setActiveTab('orders')}
          className={`pb-3 border-b-2 flex items-center gap-2 transition-colors whitespace-nowrap ${
            activeTab === 'orders'
              ? 'border-brand-600 text-brand-600'
              : 'border-transparent text-slate-500 hover:text-slate-900'
          }`}
        >
          <Package className="w-4 h-4" />
          <span>My Orders ({orders.length})</span>
        </button>

        <button
          onClick={() => setActiveTab('downloads')}
          className={`pb-3 border-b-2 flex items-center gap-2 transition-colors whitespace-nowrap ${
            activeTab === 'downloads'
              ? 'border-brand-600 text-brand-600'
              : 'border-transparent text-slate-500 hover:text-slate-900'
          }`}
        >
          <DownloadCloud className="w-4 h-4" />
          <span>Digital Downloads & Keys ({downloads.length})</span>
        </button>

        <button
          onClick={() => setActiveTab('wishlist')}
          className={`pb-3 border-b-2 flex items-center gap-2 transition-colors whitespace-nowrap ${
            activeTab === 'wishlist'
              ? 'border-brand-600 text-brand-600'
              : 'border-transparent text-slate-500 hover:text-slate-900'
          }`}
        >
          <Heart className="w-4 h-4" />
          <span>Wishlist ({wishlistIds.length})</span>
        </button>

        <button
          onClick={() => setActiveTab('addresses')}
          className={`pb-3 border-b-2 flex items-center gap-2 transition-colors whitespace-nowrap ${
            activeTab === 'addresses'
              ? 'border-brand-600 text-brand-600'
              : 'border-transparent text-slate-500 hover:text-slate-900'
          }`}
        >
          <MapPin className="w-4 h-4" />
          <span>Saved Addresses</span>
        </button>

        <button
          onClick={() => setActiveTab('profile')}
          className={`pb-3 border-b-2 flex items-center gap-2 transition-colors whitespace-nowrap ${
            activeTab === 'profile'
              ? 'border-brand-600 text-brand-600'
              : 'border-transparent text-slate-500 hover:text-slate-900'
          }`}
        >
          <User className="w-4 h-4" />
          <span>Account Settings</span>
        </button>
      </div>

      {/* Tab 1: Orders */}
      {activeTab === 'orders' && (
        <div className="space-y-6">
          {orders.length === 0 ? (
            <div className="bg-white rounded-xl border border-slate-200 p-12 text-center text-slate-500 text-xs">
              <Package className="w-8 h-8 text-slate-300 mx-auto mb-2" />
              You haven't placed any orders yet.
            </div>
          ) : (
            orders.map((order) => {
              const shipment = order.shipments?.[0];
              return (
                <div
                  key={order.id}
                  className="bg-white rounded-xl border border-slate-200 overflow-hidden shadow-subtle"
                >
                  {/* Order header row */}
                  <div className="p-4 sm:p-5 bg-slate-50 border-b border-slate-200 flex flex-wrap items-center justify-between gap-3 text-xs">
                    <div className="space-y-0.5">
                      <span className="text-slate-500">Order Placed</span>
                      <p className="font-semibold text-slate-900">
                        {new Date(order.createdAt).toLocaleDateString('en-IN', {
                          day: 'numeric',
                          month: 'short',
                          year: 'numeric',
                        })}
                      </p>
                    </div>

                    <div className="space-y-0.5">
                      <span className="text-slate-500">Order Number</span>
                      <p className="font-mono font-bold text-slate-900">{order.orderNumber}</p>
                    </div>

                    <div className="space-y-0.5">
                      <span className="text-slate-500">Total Amount</span>
                      <p className="font-bold text-slate-900">₹{order.totalAmount.toLocaleString('en-IN')}</p>
                    </div>

                    <div className="flex items-center gap-2">
                      <span
                        className={`px-2.5 py-1 rounded-full font-bold uppercase text-[10px] ${
                          order.status === 'DELIVERED'
                            ? 'bg-emerald-50 text-emerald-700 border border-emerald-200'
                            : order.status === 'SHIPPED'
                            ? 'bg-blue-50 text-blue-700 border border-blue-200'
                            : 'bg-amber-50 text-amber-700 border border-amber-200'
                        }`}
                      >
                        {order.status}
                      </span>
                      <Button
                        variant="outline"
                        size="sm"
                        onClick={() => onNavigate('order-confirmation', { orderId: order.id })}
                      >
                        Receipt
                      </Button>
                    </div>
                  </div>

                  {/* Order Items */}
                  <div className="p-4 sm:p-5 divide-y divide-slate-100">
                    {order.items.map((item) => (
                      <div key={item.id} className="py-3 flex justify-between items-center text-xs">
                        <div className="flex items-center gap-3">
                          <div className="w-12 h-12 rounded bg-slate-100 overflow-hidden shrink-0 border border-slate-200">
                            {item.product?.images?.[0]?.url ? (
                              <img src={item.product.images[0].url} alt="" className="w-full h-full object-cover" />
                            ) : (
                              <Package className="w-5 h-5 text-slate-400 m-auto mt-3" />
                            )}
                          </div>
                          <div>
                            <p className="font-semibold text-slate-900">{item.title}</p>
                            <p className="text-slate-500">
                              {item.variantTitle !== 'Standard' && item.variantTitle} (Qty: {item.quantity})
                            </p>
                          </div>
                        </div>
                        <span className="font-bold text-slate-900">
                          ₹{item.total.toLocaleString('en-IN')}
                        </span>
                      </div>
                    ))}
                  </div>

                  {/* Shipment Tracking Strip if physical */}
                  {shipment && (
                    <div className="px-5 py-3 bg-blue-50/50 border-t border-blue-100 flex items-center justify-between text-xs text-blue-900">
                      <div className="flex items-center gap-2">
                        <Truck className="w-4 h-4 text-blue-600" />
                        <span>
                          Shipped via <strong>{shipment.carrier}</strong> | Waybill: <strong>{shipment.trackingNumber}</strong>
                        </span>
                      </div>
                      <span className="font-semibold text-blue-700">Status: {shipment.status}</span>
                    </div>
                  )}
                </div>
              );
            })
          )}
        </div>
      )}

      {/* Tab 2: Digital Downloads & Licenses */}
      {activeTab === 'downloads' && (
        <div className="space-y-6">
          {downloads.length === 0 && licenses.length === 0 ? (
            <div className="bg-white rounded-xl border border-slate-200 p-12 text-center text-slate-500 text-xs">
              <DownloadCloud className="w-8 h-8 text-slate-300 mx-auto mb-2" />
              You haven't purchased any digital products yet.
            </div>
          ) : (
            <div className="space-y-4">
              {downloads.map((dl) => (
                <div
                  key={dl.id}
                  className="bg-white rounded-xl border border-slate-200 p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4 shadow-subtle"
                >
                  <div>
                    <span className="text-[10px] font-bold uppercase tracking-wider text-blue-700 bg-blue-50 px-2 py-0.5 rounded">
                      DIGITAL DOWNLOAD
                    </span>
                    <h3 className="text-sm font-bold text-slate-900 mt-1">{dl.title}</h3>
                    <p className="text-xs text-slate-500 mt-0.5">
                      Order: <strong className="font-mono text-slate-700">{dl.orderNumber}</strong> • Version: {dl.version}
                      {dl.fileSize ? ` • ${dl.fileSize}` : ''}
                    </p>
                    <p className="text-[11px] text-slate-400 mt-1">
                      Downloads: {dl.downloadsCount} / {dl.maxDownloads} • Link active until{' '}
                      {new Date(dl.expiresAt).toLocaleDateString('en-IN')}
                    </p>
                  </div>

                  <a
                    href={dl.downloadUrl}
                    download={dl.title || undefined}
                    className="inline-flex items-center gap-1.5 px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg text-xs font-semibold shadow-sm transition-colors self-start sm:self-auto"
                  >
                    <DownloadCloud className="w-4 h-4" />
                    <span>Download Package</span>
                  </a>
                </div>
              ))}

              {/* License Keys */}
              {licenses.map((lic) => (
                <div
                  key={lic.id}
                  className="bg-white rounded-xl border border-slate-200 p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4 shadow-subtle"
                >
                  <div>
                    <span className="text-[10px] font-bold uppercase tracking-wider text-purple-700 bg-purple-50 px-2 py-0.5 rounded">
                      CRYPTOGRAPHIC LICENSE
                    </span>
                    <h3 className="text-sm font-bold text-slate-900 mt-1">{lic.product.title}</h3>
                    <p className="text-xs text-slate-500 mt-0.5">
                      Order: <strong className="font-mono text-slate-700">{lic.order.orderNumber}</strong> • Status: {lic.status}
                    </p>
                  </div>

                  <div className="flex items-center gap-2">
                    <code className="text-xs font-mono font-bold text-slate-900 bg-slate-100 px-3 py-1.5 rounded border border-slate-200 select-all">
                      {lic.licenseKey}
                    </code>
                    <button
                      onClick={() => handleCopyKey(lic.licenseKey)}
                      className="p-1.5 text-slate-500 hover:text-slate-900 rounded bg-slate-50 hover:bg-slate-100 border border-slate-200"
                      aria-label="Copy license key"
                    >
                      <Copy className="w-4 h-4" />
                    </button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Tab 3: Wishlist */}
      {activeTab === 'wishlist' && (
        <div>
          {wishlistProducts.length === 0 ? (
            <div className="bg-white rounded-xl border border-slate-200 p-12 text-center text-slate-500 text-xs">
              <Heart className="w-8 h-8 text-slate-300 mx-auto mb-2" />
              Your wishlist is currently empty.
            </div>
          ) : (
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
              {wishlistProducts.map((p) => (
                <ProductCard key={p.id} product={p} onNavigate={onNavigate} />
              ))}
            </div>
          )}
        </div>
      )}

      {/* Tab 4: Addresses */}
      {activeTab === 'addresses' && (
        <div className="space-y-6">
          <div className="flex justify-between items-center">
            <h2 className="text-sm font-bold text-slate-900">Saved Delivery Addresses</h2>
            <Button
              variant="secondary"
              size="sm"
              onClick={() => setIsAddingAddress(!isAddingAddress)}
              leftIcon={<Plus className="w-3.5 h-3.5" />}
            >
              Add New Address
            </Button>
          </div>

          {isAddingAddress && (
            <form
              onSubmit={handleAddAddress}
              className="bg-white p-6 rounded-xl border border-slate-200 space-y-4 max-w-xl"
            >
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-900">New Address</h3>
              <div className="grid grid-cols-2 gap-3">
                <Input
                  label="Full Name"
                  required
                  value={newAddrFullName}
                  onChange={(e) => setNewAddrFullName(e.target.value)}
                />
                <Input
                  label="Phone"
                  required
                  value={newAddrPhone}
                  onChange={(e) => setNewAddrPhone(e.target.value)}
                />
              </div>
              <Input
                label="Address Line 1"
                required
                value={newAddrLine1}
                onChange={(e) => setNewAddrLine1(e.target.value)}
              />
              <div className="grid grid-cols-3 gap-3">
                <Input
                  label="City"
                  required
                  value={newAddrCity}
                  onChange={(e) => setNewAddrCity(e.target.value)}
                />
                <Input
                  label="State"
                  required
                  value={newAddrState}
                  onChange={(e) => setNewAddrState(e.target.value)}
                />
                <Input
                  label="PIN Code"
                  required
                  value={newAddrPin}
                  onChange={(e) => setNewAddrPin(e.target.value)}
                />
              </div>
              <div className="flex justify-end gap-2 pt-2">
                <Button type="button" variant="outline" size="sm" onClick={() => setIsAddingAddress(false)}>
                  Cancel
                </Button>
                <Button type="submit" variant="primary" size="sm">
                  Save Address
                </Button>
              </div>
            </form>
          )}

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            {user.addresses && user.addresses.length > 0 ? (
              user.addresses.map((addr) => (
                <div
                  key={addr.id}
                  className="bg-white p-5 rounded-xl border border-slate-200 flex flex-col justify-between text-xs space-y-2 shadow-subtle"
                >
                  <div>
                    <div className="flex justify-between items-center mb-1">
                      <span className="font-bold text-slate-900">{addr.fullName}</span>
                      {addr.isDefault && (
                        <span className="text-[10px] bg-slate-900 text-white px-2 py-0.5 rounded font-bold">
                          DEFAULT
                        </span>
                      )}
                    </div>
                    <p className="text-slate-600">{addr.addressLine1}</p>
                    {addr.addressLine2 && <p className="text-slate-600">{addr.addressLine2}</p>}
                    <p className="text-slate-600">
                      {addr.city}, {addr.state} - {addr.postalCode}
                    </p>
                    <p className="text-slate-500 mt-1">Phone: {addr.phone}</p>
                  </div>
                  <div className="pt-2 border-t border-slate-100 flex justify-end">
                    <button
                      onClick={() => handleDeleteAddress(addr.id)}
                      className="text-rose-600 hover:text-rose-700 flex items-center gap-1 font-semibold text-xs"
                    >
                      <Trash2 className="w-3.5 h-3.5" />
                      <span>Remove</span>
                    </button>
                  </div>
                </div>
              ))
            ) : (
              <p className="text-xs text-slate-500">No addresses saved yet.</p>
            )}
          </div>
        </div>
      )}

      {/* Tab 5: Account Profile Settings */}
      {activeTab === 'profile' && (
        <form onSubmit={handleSaveProfile} className="bg-white p-6 rounded-xl border border-slate-200 space-y-4 max-w-xl">
          <h2 className="text-sm font-bold text-slate-900 mb-2">Personal Information</h2>
          <div className="grid grid-cols-2 gap-4">
            <Input
              label="First Name"
              required
              value={firstName}
              onChange={(e) => setFirstName(e.target.value)}
            />
            <Input
              label="Last Name"
              required
              value={lastName}
              onChange={(e) => setLastName(e.target.value)}
            />
          </div>
          <Input
            label="Phone"
            value={phone}
            onChange={(e) => setPhone(e.target.value)}
            placeholder="+91 98765 11223"
          />
          <Input label="Email" disabled value={user.email} helperText="Email cannot be modified directly" />
          <div className="pt-2 flex justify-end">
            <Button type="submit" variant="primary" isLoading={isSavingProfile}>
              Save Changes
            </Button>
          </div>
        </form>
      )}
    </div>
  );
};
