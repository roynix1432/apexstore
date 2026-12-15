import React, { useState, useEffect } from 'react';
import { adminApi, productApi, categoryApi } from '../services/api';
import { AdminMetrics, Product, Category, Order } from '../types';
import { useAuth } from '../context/AuthContext';
import { useToast } from '../context/ToastContext';
import { Button } from '../components/ui/Button';
import { Input } from '../components/ui/Input';
import { Modal } from '../components/ui/Modal';
import {
  LayoutDashboard,
  Package,
  FolderTree,
  ShoppingBag,
  Users,
  Tag,
  Settings,
  TrendingUp,
  AlertTriangle,
  Plus,
  Trash2,
  Edit,
  Truck,
  CheckCircle,
  Eye,
  RefreshCw,
} from 'lucide-react';

interface AdminDashboardPageProps {
  onNavigate: (page: string, params?: Record<string, string>) => void;
}

export const AdminDashboardPage: React.FC<AdminDashboardPageProps> = ({ onNavigate }) => {
  const { user, isAdmin } = useAuth();
  const { showToast } = useToast();

  const [activeTab, setActiveTab] = useState<'metrics' | 'orders' | 'products' | 'categories' | 'coupons' | 'customers' | 'settings'>('metrics');
  const [metrics, setMetrics] = useState<AdminMetrics | null>(null);
  const [lowStockItems, setLowStockItems] = useState<any[]>([]);
  const [topProducts, setTopProducts] = useState<any[]>([]);
  const [orders, setOrders] = useState<Order[]>([]);
  const [products, setProducts] = useState<Product[]>([]);
  const [categories, setCategories] = useState<Category[]>([]);
  const [coupons, setCoupons] = useState<any[]>([]);
  const [customers, setCustomers] = useState<any[]>([]);
  const [storeSettings, setStoreSettings] = useState<Record<string, string>>({});
  const [isLoading, setIsLoading] = useState(true);

  // Status update modal state
  const [selectedOrderForStatus, setSelectedOrderForStatus] = useState<Order | null>(null);
  const [newStatus, setNewStatus] = useState<string>('PROCESSING');
  const [carrier, setCarrier] = useState('BlueDart Express');
  const [trackingNumber, setTrackingNumber] = useState('');
  const [isUpdatingStatus, setIsUpdatingStatus] = useState(false);

  // New Category modal state
  const [isNewCategoryOpen, setIsNewCategoryOpen] = useState(false);
  const [catName, setCatName] = useState('');
  const [catSlug, setCatSlug] = useState('');
  const [catParentId, setCatParentId] = useState<string>('');

  // New Coupon modal state
  const [isNewCouponOpen, setIsNewCouponOpen] = useState(false);
  const [couponCode, setCouponCode] = useState('');
  const [couponType, setCouponType] = useState<'PERCENTAGE' | 'FIXED_AMOUNT'>('PERCENTAGE');
  const [couponVal, setCouponVal] = useState<number>(10);
  const [couponMin, setCouponMin] = useState<number>(500);

  // Whop Redirect & Product Modal state
  const [editingWhopProduct, setEditingWhopProduct] = useState<Product | null>(null);
  const [whopCheckoutUrlInput, setWhopCheckoutUrlInput] = useState('');
  const [whopPlanIdInput, setWhopPlanIdInput] = useState('');
  const [isNewProductOpen, setIsNewProductOpen] = useState(false);
  const [newProdTitle, setNewProdTitle] = useState('');
  const [newProdSlug, setNewProdSlug] = useState('');
  const [newProdPrice, setNewProdPrice] = useState('1999');
  const [newProdType, setNewProdType] = useState<'DIGITAL' | 'SUBSCRIPTION' | 'PHYSICAL'>('DIGITAL');
  const [newProdCategoryId, setNewProdCategoryId] = useState('');
  const [newProdDesc, setNewProdDesc] = useState('');
  const [newProdWhopUrl, setNewProdWhopUrl] = useState('');

  // Load all initial admin data
  const loadDashboardData = async () => {
    setIsLoading(true);
    try {
      const [metricsRes, ordersRes, productsRes, catRes, couponsRes, customersRes, settingsRes] =
        await Promise.all([
          adminApi.getMetrics(),
          adminApi.getOrders({ limit: 50 }),
          productApi.getProducts({ limit: 200 }),
          categoryApi.getAllAdmin(),
          adminApi.getCoupons(),
          adminApi.getCustomers(),
          adminApi.getSettings(),
        ]);

      if (metricsRes.data.success) {
        setMetrics(metricsRes.data.data.metrics);
        setLowStockItems(metricsRes.data.data.lowStockItems || []);
        setTopProducts(metricsRes.data.data.topSellingProducts || []);
      }
      if (ordersRes.data.success) setOrders(ordersRes.data.data.orders);
      if (productsRes.data.success) setProducts(productsRes.data.data.products);
      if (catRes.data.success) setCategories(catRes.data.data);
      if (couponsRes.data.success) setCoupons(couponsRes.data.data);
      if (customersRes.data.success) setCustomers(customersRes.data.data);
      if (settingsRes.data.success) setStoreSettings(settingsRes.data.data);
    } catch (err) {
      console.error('Failed to load admin telemetry:', err);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    if (isAdmin) {
      loadDashboardData();
    }
  }, [isAdmin]);

  if (!isAdmin) {
    return (
      <div className="max-w-xl mx-auto px-4 py-20 text-center">
        <h2 className="text-xl font-bold text-slate-900 mb-2">Access Denied</h2>
        <p className="text-xs text-slate-500 mb-6">
          Administrator privileges are required to access this console.
        </p>
        <Button variant="primary" onClick={() => onNavigate('login', { redirect: 'admin' })}>
          Sign In as Administrator
        </Button>
      </div>
    );
  }

  const handleUpdateOrderStatus = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedOrderForStatus) return;

    setIsUpdatingStatus(true);
    try {
      const res = await adminApi.updateOrderStatus(selectedOrderForStatus.id, {
        status: newStatus,
        carrier,
        trackingNumber: trackingNumber || undefined,
      });

      if (res.data.success) {
        showToast(`Order status updated to ${newStatus}`);
        setSelectedOrderForStatus(null);
        await loadDashboardData();
      }
    } catch (err: any) {
      showToast(err.response?.data?.message || 'Failed to update order status', 'error');
    } finally {
      setIsUpdatingStatus(false);
    }
  };

  const handleCreateCategory = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!catName || !catSlug) return;
    try {
      const res = await categoryApi.create({
        name: catName.trim(),
        slug: catSlug.trim().toLowerCase(),
        parentId: catParentId || null,
      });
      if (res.data.success) {
        showToast('Category created');
        setIsNewCategoryOpen(false);
        setCatName('');
        setCatSlug('');
        await loadDashboardData();
      }
    } catch (err: any) {
      showToast(err.response?.data?.message || 'Failed to create category', 'error');
    }
  };

  const handleDeleteCategory = async (id: string) => {
    if (!window.confirm('Are you sure you want to delete this category?')) return;
    try {
      await categoryApi.delete(id);
      showToast('Category deleted');
      await loadDashboardData();
    } catch (err: any) {
      showToast(err.response?.data?.message || 'Failed to delete category', 'error');
    }
  };

  const handleCreateCoupon = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!couponCode) return;
    try {
      const res = await adminApi.createCoupon({
        code: couponCode.toUpperCase().trim(),
        discountType: couponType,
        discountValue: couponVal,
        minOrderAmount: couponMin,
      });
      if (res.data.success) {
        showToast('Coupon created');
        setIsNewCouponOpen(false);
        setCouponCode('');
        await loadDashboardData();
      }
    } catch (err: any) {
      showToast(err.response?.data?.message || 'Failed to create coupon', 'error');
    }
  };

  const handleDeleteCoupon = async (id: string) => {
    try {
      await adminApi.deleteCoupon(id);
      showToast('Coupon removed');
      await loadDashboardData();
    } catch (err) {
      showToast('Failed to delete coupon', 'error');
    }
  };

  const handleSaveWhopConfig = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!editingWhopProduct) return;
    try {
      const res = await productApi.update(editingWhopProduct.id, {
        whopCheckoutUrl: whopCheckoutUrlInput.trim() || null,
        whopPlanId: whopPlanIdInput.trim() || null,
      });
      if (res.data.success) {
        showToast('Whop checkout redirect settings saved');
        setEditingWhopProduct(null);
        await loadDashboardData();
      }
    } catch (err: any) {
      showToast(err.response?.data?.message || 'Failed to save Whop redirect URL', 'error');
    }
  };

  const handleCreateProduct = async (e: React.FormEvent) => {
    e.preventDefault();
    const catId = newProdCategoryId || categories[0]?.id;
    if (!catId) {
      showToast('Create a category first', 'error');
      return;
    }
    try {
      const res = await productApi.create({
        title: newProdTitle.trim(),
        slug: newProdSlug.trim(),
        description: newProdDesc.trim() || newProdTitle.trim(),
        shortDescription: newProdDesc.trim().slice(0, 140),
        productType: newProdType,
        basePrice: parseFloat(newProdPrice),
        categoryId: catId,
        whopCheckoutUrl: newProdWhopUrl.trim() || null,
        deliveryInfo:
          newProdType === 'PHYSICAL'
            ? 'Standard courier delivery.'
            : 'Instant digital download & license key via ApexStore or Whop checkout.',
      });
      if (res.data.success) {
        showToast('Product created successfully');
        setIsNewProductOpen(false);
        setNewProdTitle('');
        setNewProdSlug('');
        setNewProdDesc('');
        setNewProdWhopUrl('');
        await loadDashboardData();
      }
    } catch (err: any) {
      showToast(err.response?.data?.message || 'Failed to create product', 'error');
    }
  };

  const handleSaveSettings = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const res = await adminApi.updateSettings(storeSettings);
      if (res.data.success) {
        showToast('Store settings saved successfully');
      }
    } catch (err) {
      showToast('Failed to update settings', 'error');
    }
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
      {/* Top Admin Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-200">
        <div>
          <div className="flex items-center gap-2">
            <span className="w-2.5 h-2.5 rounded-full bg-emerald-500 animate-pulse" />
            <h1 className="text-xl font-bold tracking-tight text-slate-900">
              ApexStore Operations & Administration Console
            </h1>
          </div>
          <p className="text-xs text-slate-500 mt-0.5">
            Real-time management for catalog, orders, dynamic taxonomy, customers, and store settings
          </p>
        </div>

        <div className="flex items-center gap-2">
          <Button
            variant="outline"
            size="sm"
            onClick={loadDashboardData}
            leftIcon={<RefreshCw className="w-3.5 h-3.5" />}
          >
            Refresh Data
          </Button>
          <Button variant="secondary" size="sm" onClick={() => onNavigate('home')}>
            Storefront
          </Button>
        </div>
      </div>

      {/* Admin Navigation Tabs */}
      <div className="flex border-b border-slate-200 gap-6 overflow-x-auto text-xs font-semibold">
        <button
          onClick={() => setActiveTab('metrics')}
          className={`pb-3 border-b-2 flex items-center gap-2 transition-colors whitespace-nowrap ${
            activeTab === 'metrics'
              ? 'border-brand-600 text-brand-600'
              : 'border-transparent text-slate-500 hover:text-slate-900'
          }`}
        >
          <LayoutDashboard className="w-4 h-4" />
          <span>Overview & KPIs</span>
        </button>

        <button
          onClick={() => setActiveTab('orders')}
          className={`pb-3 border-b-2 flex items-center gap-2 transition-colors whitespace-nowrap ${
            activeTab === 'orders'
              ? 'border-brand-600 text-brand-600'
              : 'border-transparent text-slate-500 hover:text-slate-900'
          }`}
        >
          <Package className="w-4 h-4" />
          <span>Orders ({orders.length})</span>
        </button>

        <button
          onClick={() => setActiveTab('products')}
          className={`pb-3 border-b-2 flex items-center gap-2 transition-colors whitespace-nowrap ${
            activeTab === 'products'
              ? 'border-brand-600 text-brand-600'
              : 'border-transparent text-slate-500 hover:text-slate-900'
          }`}
        >
          <ShoppingBag className="w-4 h-4" />
          <span>Catalog ({products.length})</span>
        </button>

        <button
          onClick={() => setActiveTab('categories')}
          className={`pb-3 border-b-2 flex items-center gap-2 transition-colors whitespace-nowrap ${
            activeTab === 'categories'
              ? 'border-brand-600 text-brand-600'
              : 'border-transparent text-slate-500 hover:text-slate-900'
          }`}
        >
          <FolderTree className="w-4 h-4" />
          <span>Category Tree ({categories.length})</span>
        </button>

        <button
          onClick={() => setActiveTab('coupons')}
          className={`pb-3 border-b-2 flex items-center gap-2 transition-colors whitespace-nowrap ${
            activeTab === 'coupons'
              ? 'border-brand-600 text-brand-600'
              : 'border-transparent text-slate-500 hover:text-slate-900'
          }`}
        >
          <Tag className="w-4 h-4" />
          <span>Coupons ({coupons.length})</span>
        </button>

        <button
          onClick={() => setActiveTab('customers')}
          className={`pb-3 border-b-2 flex items-center gap-2 transition-colors whitespace-nowrap ${
            activeTab === 'customers'
              ? 'border-brand-600 text-brand-600'
              : 'border-transparent text-slate-500 hover:text-slate-900'
          }`}
        >
          <Users className="w-4 h-4" />
          <span>Customers ({customers.length})</span>
        </button>

        <button
          onClick={() => setActiveTab('settings')}
          className={`pb-3 border-b-2 flex items-center gap-2 transition-colors whitespace-nowrap ${
            activeTab === 'settings'
              ? 'border-brand-600 text-brand-600'
              : 'border-transparent text-slate-500 hover:text-slate-900'
          }`}
        >
          <Settings className="w-4 h-4" />
          <span>Store Settings</span>
        </button>
      </div>

      {/* Tab 1: Overview & KPIs */}
      {activeTab === 'metrics' && metrics && (
        <div className="space-y-8">
          {/* KPI Cards Grid */}
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
            <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-subtle space-y-1">
              <span className="text-[11px] font-bold text-slate-400 uppercase tracking-wider">
                Total Revenue
              </span>
              <p className="text-2xl font-extrabold text-slate-900">
                ₹{metrics.totalRevenue.toLocaleString('en-IN')}
              </p>
              <span className="text-[10px] text-emerald-600 font-semibold flex items-center gap-1">
                <TrendingUp className="w-3 h-3" />
                Verified captured sales
              </span>
            </div>

            <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-subtle space-y-1">
              <span className="text-[11px] font-bold text-slate-400 uppercase tracking-wider">
                Total Orders
              </span>
              <p className="text-2xl font-extrabold text-slate-900">{metrics.totalOrders}</p>
              <span className="text-[10px] text-slate-500 font-medium">
                {metrics.deliveredOrders} delivered, {metrics.shippedOrders} in transit
              </span>
            </div>

            <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-subtle space-y-1">
              <span className="text-[11px] font-bold text-slate-400 uppercase tracking-wider">
                Active Catalog
              </span>
              <p className="text-2xl font-extrabold text-slate-900">{metrics.totalProducts}</p>
              <span className="text-[10px] text-brand-600 font-medium">Physical & Digital SKUs</span>
            </div>

            <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-subtle space-y-1">
              <span className="text-[11px] font-bold text-slate-400 uppercase tracking-wider">
                Customers
              </span>
              <p className="text-2xl font-extrabold text-slate-900">{metrics.totalCustomers}</p>
              <span className="text-[10px] text-purple-600 font-medium">Registered buyer accounts</span>
            </div>
          </div>

          {/* Low Stock Alerts & Best Sellers Grid */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Low stock table */}
            <div className="bg-white rounded-xl border border-slate-200 p-5 space-y-4 shadow-subtle">
              <div className="flex items-center justify-between">
                <h3 className="text-sm font-bold text-slate-900 flex items-center gap-2">
                  <AlertTriangle className="w-4 h-4 text-amber-500" />
                  <span>Low Inventory Alerts</span>
                </h3>
                <span className="text-xs text-amber-600 font-semibold bg-amber-50 px-2 py-0.5 rounded">
                  {lowStockItems.length} SKUs low
                </span>
              </div>

              {lowStockItems.length === 0 ? (
                <p className="text-xs text-slate-500">All physical inventory healthy.</p>
              ) : (
                <div className="divide-y divide-slate-100 text-xs">
                  {lowStockItems.map((item) => (
                    <div key={item.id} className="py-2.5 flex justify-between items-center">
                      <div>
                        <p className="font-semibold text-slate-900">{item.productTitle}</p>
                        <p className="text-slate-400">
                          {item.variantTitle} • <span className="font-mono">{item.sku}</span>
                        </p>
                      </div>
                      <span className="font-bold text-amber-700 bg-amber-50 px-2 py-0.5 rounded">
                        {item.quantity} units remaining
                      </span>
                    </div>
                  ))}
                </div>
              )}
            </div>

            {/* Best Sellers */}
            <div className="bg-white rounded-xl border border-slate-200 p-5 space-y-4 shadow-subtle">
              <h3 className="text-sm font-bold text-slate-900 flex items-center gap-2">
                <TrendingUp className="w-4 h-4 text-brand-600" />
                <span>Top Selling Products</span>
              </h3>

              <div className="divide-y divide-slate-100 text-xs">
                {topProducts.map((p) => (
                  <div key={p.id} className="py-2.5 flex items-center justify-between">
                    <div className="flex items-center gap-2.5">
                      <div className="w-8 h-8 rounded bg-slate-100 overflow-hidden shrink-0">
                        {p.thumbnail && <img src={p.thumbnail} alt="" className="w-full h-full object-cover" />}
                      </div>
                      <div>
                        <p className="font-semibold text-slate-900">{p.title}</p>
                        <p className="text-slate-400">{p.productType}</p>
                      </div>
                    </div>
                    <div className="text-right">
                      <span className="font-bold text-slate-900">{p.salesCount} sold</span>
                      <p className="text-[10px] text-slate-400">₹{p.basePrice.toLocaleString('en-IN')}</p>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Tab 2: Orders Management */}
      {activeTab === 'orders' && (
        <div className="bg-white rounded-xl border border-slate-200 overflow-hidden shadow-subtle">
          <div className="p-4 border-b border-slate-200 flex justify-between items-center">
            <h2 className="text-sm font-bold text-slate-900">All Store Orders</h2>
            <span className="text-xs text-slate-500">{orders.length} total</span>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-xs text-left">
              <thead className="bg-slate-50 border-b border-slate-200 text-slate-500 font-semibold">
                <tr>
                  <th className="py-3 px-4">Order #</th>
                  <th className="py-3 px-4">Customer</th>
                  <th className="py-3 px-4">Date</th>
                  <th className="py-3 px-4">Total</th>
                  <th className="py-3 px-4">Payment</th>
                  <th className="py-3 px-4">Fulfillment Status</th>
                  <th className="py-3 px-4 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {orders.map((o) => (
                  <tr key={o.id} className="hover:bg-slate-50/50">
                    <td className="py-3.5 px-4 font-mono font-bold text-slate-900">{o.orderNumber}</td>
                    <td className="py-3.5 px-4">
                      <p className="font-semibold text-slate-900">{o.customerName}</p>
                      <p className="text-slate-400">{o.customerEmail}</p>
                    </td>
                    <td className="py-3.5 px-4 text-slate-500">
                      {new Date(o.createdAt).toLocaleDateString('en-IN')}
                    </td>
                    <td className="py-3.5 px-4 font-bold text-slate-900">
                      ₹{o.totalAmount.toLocaleString('en-IN')}
                    </td>
                    <td className="py-3.5 px-4">
                      <span className="text-[10px] font-bold text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded border border-emerald-200">
                        {o.paymentStatus}
                      </span>
                    </td>
                    <td className="py-3.5 px-4">
                      <span
                        className={`text-[10px] font-bold uppercase px-2 py-0.5 rounded ${
                          o.status === 'DELIVERED'
                            ? 'bg-emerald-50 text-emerald-700 border border-emerald-200'
                            : o.status === 'SHIPPED'
                            ? 'bg-blue-50 text-blue-700 border border-blue-200'
                            : 'bg-amber-50 text-amber-700 border border-amber-200'
                        }`}
                      >
                        {o.status}
                      </span>
                    </td>
                    <td className="py-3.5 px-4 text-right space-x-2">
                      <button
                        onClick={() => {
                          setSelectedOrderForStatus(o);
                          setNewStatus(o.status);
                        }}
                        className="text-brand-600 hover:text-brand-800 font-semibold"
                      >
                        Update Status
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Tab 3: Catalog Management */}
      {activeTab === 'products' && (
        <div className="bg-white rounded-xl border border-slate-200 overflow-hidden shadow-subtle space-y-4 p-5">
          <div className="flex justify-between items-center">
            <div>
              <h2 className="text-sm font-bold text-slate-900">Catalog Inventory</h2>
              <p className="text-xs text-slate-500">Manage SKUs, prices, categories, and inventory</p>
            </div>
            <Button
              variant="primary"
              size="sm"
              onClick={() => {
                setNewProdCategoryId(categories[0]?.id || '');
                setIsNewProductOpen(true);
              }}
              leftIcon={<Plus className="w-3.5 h-3.5" />}
            >
              Add New Product
            </Button>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-xs text-left">
              <thead className="bg-slate-50 border-b border-slate-200 text-slate-500 font-semibold">
                <tr>
                  <th className="py-3 px-3">Product</th>
                  <th className="py-3 px-3">Type</th>
                  <th className="py-3 px-3">Category</th>
                  <th className="py-3 px-3">Price</th>
                  <th className="py-3 px-3">Inventory</th>
                  <th className="py-3 px-3">Sales</th>
                  <th className="py-3 px-3 text-right">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {products.map((p) => {
                  const totalStock = p.variants.reduce(
                    (sum, v) => sum + (v.inventory?.quantity || 0),
                    0
                  );
                  return (
                    <tr key={p.id} className="hover:bg-slate-50/50">
                      <td className="py-3 px-3 flex items-center gap-2.5">
                        <div className="w-9 h-9 rounded bg-slate-100 overflow-hidden shrink-0">
                          {p.images[0] && <img src={p.images[0].url} alt="" className="w-full h-full object-cover" />}
                        </div>
                        <div>
                          <p className="font-semibold text-slate-900">{p.title}</p>
                          <span className="font-mono text-slate-400 text-[10px]">{p.sku}</span>
                        </div>
                      </td>
                      <td className="py-3 px-3">
                        <span className="text-[10px] font-bold bg-slate-100 text-slate-700 px-2 py-0.5 rounded">
                          {p.productType}
                        </span>
                      </td>
                      <td className="py-3 px-3 text-slate-600">{p.category?.name}</td>
                      <td className="py-3 px-3 font-bold text-slate-900">
                        ₹{p.basePrice.toLocaleString('en-IN')}
                      </td>
                      <td className="py-3 px-3">
                        {p.productType === 'PHYSICAL' ? (
                          <span className={`font-semibold ${totalStock <= 5 ? 'text-amber-600' : 'text-slate-800'}`}>
                            {totalStock} in stock
                          </span>
                        ) : (
                          <span className="text-blue-600 font-semibold">Unlimited Digital</span>
                        )}
                      </td>
                      <td className="py-3 px-3 text-slate-600">{p.salesCount} sold</td>
                      <td className="py-3 px-3 text-right space-x-3">
                        <button
                          onClick={() => {
                            setEditingWhopProduct(p);
                            setWhopCheckoutUrlInput(p.whopCheckoutUrl || '');
                            setWhopPlanIdInput(p.whopPlanId || '');
                          }}
                          className="text-orange-600 hover:text-orange-800 font-semibold"
                        >
                          {p.whopCheckoutUrl ? 'Whop Linked' : 'Set Whop URL'}
                        </button>
                        <button
                          onClick={() => onNavigate('product-detail', { slug: p.slug })}
                          className="text-brand-600 hover:text-brand-800 font-semibold"
                        >
                          View
                        </button>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Tab 4: Category Tree Management */}
      {activeTab === 'categories' && (
        <div className="bg-white rounded-xl border border-slate-200 p-5 space-y-4 shadow-subtle">
          <div className="flex justify-between items-center">
            <div>
              <h2 className="text-sm font-bold text-slate-900">Dynamic Taxonomy Tree</h2>
              <p className="text-xs text-slate-500">
                Hierarchical category structure with nesting, slug generation, and live product counts
              </p>
            </div>
            <Button
              variant="primary"
              size="sm"
              onClick={() => setIsNewCategoryOpen(true)}
              leftIcon={<Plus className="w-3.5 h-3.5" />}
            >
              Add Category
            </Button>
          </div>

          <div className="divide-y divide-slate-100 text-xs">
            {categories.map((cat) => (
              <div key={cat.id} className="py-3 flex items-center justify-between">
                <div>
                  <span className="font-bold text-slate-900 text-sm">{cat.name}</span>
                  <span className="ml-2 font-mono text-slate-400">/{cat.slug}</span>
                  {cat.parent && (
                    <span className="ml-2 text-[10px] bg-slate-100 text-slate-600 px-1.5 py-0.5 rounded">
                      Subcategory of {cat.parent.name}
                    </span>
                  )}
                  <p className="text-slate-500 mt-0.5">
                    {cat._count?.products || 0} active products
                  </p>
                </div>
                <button
                  onClick={() => handleDeleteCategory(cat.id)}
                  className="p-1.5 text-slate-400 hover:text-rose-600 transition-colors"
                  aria-label="Delete category"
                >
                  <Trash2 className="w-4 h-4" />
                </button>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Tab 5: Coupons & Promotions */}
      {activeTab === 'coupons' && (
        <div className="bg-white rounded-xl border border-slate-200 p-5 space-y-4 shadow-subtle">
          <div className="flex justify-between items-center">
            <div>
              <h2 className="text-sm font-bold text-slate-900">Discount Coupons</h2>
              <p className="text-xs text-slate-500">Manage promotional codes, minimum cart rules, and limits</p>
            </div>
            <Button
              variant="primary"
              size="sm"
              onClick={() => setIsNewCouponOpen(true)}
              leftIcon={<Plus className="w-3.5 h-3.5" />}
            >
              Create Coupon
            </Button>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-xs text-left">
              <thead className="bg-slate-50 border-b border-slate-200 text-slate-500 font-semibold">
                <tr>
                  <th className="py-2.5 px-3">Code</th>
                  <th className="py-2.5 px-3">Type</th>
                  <th className="py-2.5 px-3">Value</th>
                  <th className="py-2.5 px-3">Min Order</th>
                  <th className="py-2.5 px-3">Redemptions</th>
                  <th className="py-2.5 px-3 text-right">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {coupons.map((c) => (
                  <tr key={c.id}>
                    <td className="py-3 px-3 font-mono font-bold text-slate-900">{c.code}</td>
                    <td className="py-3 px-3 text-slate-600">{c.discountType}</td>
                    <td className="py-3 px-3 font-bold text-emerald-700">
                      {c.discountType === 'PERCENTAGE' ? `${c.discountValue}%` : `₹${c.discountValue}`}
                    </td>
                    <td className="py-3 px-3 text-slate-600">₹{c.minOrderAmount}</td>
                    <td className="py-3 px-3 text-slate-600">{c.usageCount} used</td>
                    <td className="py-3 px-3 text-right">
                      <button
                        onClick={() => handleDeleteCoupon(c.id)}
                        className="text-rose-600 hover:text-rose-800 font-semibold"
                      >
                        Delete
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Tab 6: Customers Directory */}
      {activeTab === 'customers' && (
        <div className="bg-white rounded-xl border border-slate-200 overflow-hidden shadow-subtle p-5 space-y-4">
          <h2 className="text-sm font-bold text-slate-900">Customer Directory</h2>
          <div className="overflow-x-auto">
            <table className="w-full text-xs text-left">
              <thead className="bg-slate-50 border-b border-slate-200 text-slate-500 font-semibold">
                <tr>
                  <th className="py-2.5 px-3">Customer</th>
                  <th className="py-2.5 px-3">Email</th>
                  <th className="py-2.5 px-3">Phone</th>
                  <th className="py-2.5 px-3">Total Orders</th>
                  <th className="py-2.5 px-3">Lifetime Spend</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {customers.map((c) => (
                  <tr key={c.id}>
                    <td className="py-3 px-3 font-bold text-slate-900">{c.name}</td>
                    <td className="py-3 px-3 text-slate-600">{c.email}</td>
                    <td className="py-3 px-3 text-slate-500">{c.phone || 'N/A'}</td>
                    <td className="py-3 px-3 text-slate-700 font-medium">{c.totalOrders}</td>
                    <td className="py-3 px-3 font-bold text-slate-900">
                      ₹{c.totalSpent.toLocaleString('en-IN')}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Tab 7: Store Settings Editor */}
      {activeTab === 'settings' && (
        <form onSubmit={handleSaveSettings} className="bg-white rounded-xl border border-slate-200 p-6 space-y-4 max-w-2xl shadow-subtle">
          <h2 className="text-sm font-bold text-slate-900 border-b border-slate-100 pb-2">
            Storefront Configuration & Marketing
          </h2>

          <Input
            label="Store Brand Name"
            value={storeSettings.store_name || ''}
            onChange={(e) => setStoreSettings({ ...storeSettings, store_name: e.target.value })}
          />

          <Input
            label="Announcement Banner Text"
            value={storeSettings.announcement_bar || ''}
            onChange={(e) => setStoreSettings({ ...storeSettings, announcement_bar: e.target.value })}
            helperText="Displayed in the top announcement bar on every page"
          />

          <div className="grid grid-cols-2 gap-4">
            <Input
              label="Standard Shipping Rate (₹)"
              value={storeSettings.standard_shipping_rate || ''}
              onChange={(e) => setStoreSettings({ ...storeSettings, standard_shipping_rate: e.target.value })}
            />
            <Input
              label="Free Shipping Order Threshold (₹)"
              value={storeSettings.free_shipping_threshold || ''}
              onChange={(e) => setStoreSettings({ ...storeSettings, free_shipping_threshold: e.target.value })}
            />
          </div>

          <div className="pt-2 flex justify-end">
            <Button type="submit" variant="primary">
              Save Store Settings
            </Button>
          </div>
        </form>
      )}

      {/* Modal: Update Order Status & Waybill */}
      {selectedOrderForStatus && (
        <Modal
          isOpen={Boolean(selectedOrderForStatus)}
          onClose={() => setSelectedOrderForStatus(null)}
          title={`Update Status: ${selectedOrderForStatus.orderNumber}`}
          description="Transition order fulfillment and provide carrier tracking details"
        >
          <form onSubmit={handleUpdateOrderStatus} className="space-y-4">
            <div>
              <label className="text-xs font-semibold text-slate-700 block mb-1">
                Fulfillment Status
              </label>
              <select
                value={newStatus}
                onChange={(e) => setNewStatus(e.target.value)}
                className="w-full h-10 px-3 bg-white border border-slate-300 rounded-lg text-sm font-semibold text-slate-800 focus:outline-none focus:ring-1 focus:ring-brand-500"
              >
                <option value="PAID">PAID</option>
                <option value="PROCESSING">PROCESSING</option>
                <option value="PACKED">PACKED</option>
                <option value="SHIPPED">SHIPPED</option>
                <option value="DELIVERED">DELIVERED</option>
                <option value="CANCELLED">CANCELLED</option>
                <option value="REFUNDED">REFUNDED</option>
              </select>
            </div>

            {newStatus === 'SHIPPED' && (
              <>
                <Input
                  label="Logistics Carrier"
                  value={carrier}
                  onChange={(e) => setCarrier(e.target.value)}
                  placeholder="BlueDart Express / Delhivery"
                />
                <Input
                  label="Tracking Number / Waybill"
                  required
                  value={trackingNumber}
                  onChange={(e) => setTrackingNumber(e.target.value)}
                  placeholder="BD-99120482IN"
                />
              </>
            )}

            <div className="flex justify-end gap-2 pt-2 border-t border-slate-100">
              <Button type="button" variant="outline" onClick={() => setSelectedOrderForStatus(null)}>
                Cancel
              </Button>
              <Button type="submit" variant="primary" isLoading={isUpdatingStatus}>
                Update Order
              </Button>
            </div>
          </form>
        </Modal>
      )}

      {/* Modal: New Category */}
      {isNewCategoryOpen && (
        <Modal
          isOpen={isNewCategoryOpen}
          onClose={() => setIsNewCategoryOpen(false)}
          title="Create New Category"
          description="Add a top-level department or nested subcategory to the catalog"
        >
          <form onSubmit={handleCreateCategory} className="space-y-4">
            <Input
              label="Category Name"
              required
              value={catName}
              onChange={(e) => {
                setCatName(e.target.value);
                setCatSlug(e.target.value.toLowerCase().replace(/\s+/g, '-'));
              }}
              placeholder="e.g. Smart Wearables"
            />
            <Input
              label="URL Slug"
              required
              value={catSlug}
              onChange={(e) => setCatSlug(e.target.value)}
              placeholder="smart-wearables"
            />
            <div>
              <label className="text-xs font-semibold text-slate-700 block mb-1">
                Parent Category (Optional)
              </label>
              <select
                value={catParentId}
                onChange={(e) => setCatParentId(e.target.value)}
                className="w-full h-10 px-3 bg-white border border-slate-300 rounded-lg text-sm font-medium text-slate-800"
              >
                <option value="">None (Top-Level Category)</option>
                {categories.map((c) => (
                  <option key={c.id} value={c.id}>
                    {c.name}
                  </option>
                ))}
              </select>
            </div>
            <div className="flex justify-end gap-2 pt-2 border-t border-slate-100">
              <Button type="button" variant="outline" onClick={() => setIsNewCategoryOpen(false)}>
                Cancel
              </Button>
              <Button type="submit" variant="primary">
                Create Category
              </Button>
            </div>
          </form>
        </Modal>
      )}

      {/* Modal: New Coupon */}
      {isNewCouponOpen && (
        <Modal
          isOpen={isNewCouponOpen}
          onClose={() => setIsNewCouponOpen(false)}
          title="Create Promotional Coupon"
          description="Issue percentage or fixed price deduction codes"
        >
          <form onSubmit={handleCreateCoupon} className="space-y-4">
            <Input
              label="Coupon Code"
              required
              value={couponCode}
              onChange={(e) => setCouponCode(e.target.value)}
              placeholder="e.g. FLASH20"
            />
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="text-xs font-semibold text-slate-700 block mb-1">Discount Type</label>
                <select
                  value={couponType}
                  onChange={(e) => setCouponType(e.target.value as any)}
                  className="w-full h-10 px-3 bg-white border border-slate-300 rounded-lg text-sm"
                >
                  <option value="PERCENTAGE">Percentage (%)</option>
                  <option value="FIXED_AMOUNT">Fixed Amount (₹)</option>
                </select>
              </div>
              <Input
                label="Value"
                type="number"
                required
                value={couponVal}
                onChange={(e) => setCouponVal(parseFloat(e.target.value))}
              />
            </div>
            <Input
              label="Minimum Order Amount (₹)"
              type="number"
              value={couponMin}
              onChange={(e) => setCouponMin(parseFloat(e.target.value))}
            />
            <div className="flex justify-end gap-2 pt-2 border-t border-slate-100">
              <Button type="button" variant="outline" onClick={() => setIsNewCouponOpen(false)}>
                Cancel
              </Button>
              <Button type="submit" variant="primary">
                Create Coupon
              </Button>
            </div>
          </form>
        </Modal>
      )}

      {/* Modal: Whop Redirect Configuration */}
      {editingWhopProduct && (
        <Modal
          isOpen={Boolean(editingWhopProduct)}
          onClose={() => setEditingWhopProduct(null)}
          title={`Whop Checkout Redirect: ${editingWhopProduct.title}`}
          description="Attach a live Whop Checkout URL or Plan ID (leave blank to use Whop API / Sandbox redirect)"
        >
          <form onSubmit={handleSaveWhopConfig} className="space-y-4">
            <Input
              label="Whop Checkout Redirect URL"
              type="url"
              value={whopCheckoutUrlInput}
              onChange={(e) => setWhopCheckoutUrlInput(e.target.value)}
              placeholder="https://whop.com/checkout/plan_..."
              helperText="Customers will be redirected here on checkout and returned to ApexStore confirmation."
            />
            <Input
              label="Whop Plan ID (Optional, for Checkout Configurations API)"
              value={whopPlanIdInput}
              onChange={(e) => setWhopPlanIdInput(e.target.value)}
              placeholder="plan_xxxxxxxxxxxxx"
            />
            <div className="flex justify-end gap-2 pt-2 border-t border-slate-100">
              <Button type="button" variant="outline" onClick={() => setEditingWhopProduct(null)}>
                Cancel
              </Button>
              <Button type="submit" variant="primary">
                Save Whop Redirect
              </Button>
            </div>
          </form>
        </Modal>
      )}

      {/* Modal: Create Product */}
      {isNewProductOpen && (
        <Modal
          isOpen={isNewProductOpen}
          onClose={() => setIsNewProductOpen(false)}
          title="Add New Digital or Store Product"
          description="Create a Whop-ToS-compliant product with optional external Whop checkout URL"
        >
          <form onSubmit={handleCreateProduct} className="space-y-3">
            <Input
              label="Product Title"
              required
              value={newProdTitle}
              onChange={(e) => {
                setNewProdTitle(e.target.value);
                setNewProdSlug(
                  e.target.value
                    .toLowerCase()
                    .replace(/[^a-z0-9]+/g, '-')
                    .replace(/(^-|-$)/g, '')
                );
              }}
              placeholder="e.g. Next.js SaaS Starter Kit"
            />
            <Input
              label="URL Slug"
              required
              value={newProdSlug}
              onChange={(e) => setNewProdSlug(e.target.value)}
            />
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="text-xs font-semibold text-slate-700 block mb-1">Format</label>
                <select
                  value={newProdType}
                  onChange={(e) => setNewProdType(e.target.value as any)}
                  className="w-full h-10 px-3 bg-white border border-slate-300 rounded-lg text-sm"
                >
                  <option value="DIGITAL">DIGITAL</option>
                  <option value="SUBSCRIPTION">SUBSCRIPTION</option>
                  <option value="PHYSICAL">PHYSICAL</option>
                </select>
              </div>
              <Input
                label="Price (₹)"
                type="number"
                required
                value={newProdPrice}
                onChange={(e) => setNewProdPrice(e.target.value)}
              />
            </div>
            <div>
              <label className="text-xs font-semibold text-slate-700 block mb-1">Category</label>
              <select
                value={newProdCategoryId}
                onChange={(e) => setNewProdCategoryId(e.target.value)}
                className="w-full h-10 px-3 bg-white border border-slate-300 rounded-lg text-sm"
              >
                {categories.map((c) => (
                  <option key={c.id} value={c.id}>
                    {c.name}
                  </option>
                ))}
              </select>
            </div>
            <Input
              label="Description"
              required
              value={newProdDesc}
              onChange={(e) => setNewProdDesc(e.target.value)}
              placeholder="Clear deliverables and license scope (no lifetime or ROI claims)"
            />
            <Input
              label="Whop Checkout URL (Optional)"
              type="url"
              value={newProdWhopUrl}
              onChange={(e) => setNewProdWhopUrl(e.target.value)}
              placeholder="https://whop.com/checkout/plan_..."
            />
            <div className="flex justify-end gap-2 pt-2 border-t border-slate-100">
              <Button type="button" variant="outline" onClick={() => setIsNewProductOpen(false)}>
                Cancel
              </Button>
              <Button type="submit" variant="primary">
                Create Product
              </Button>
            </div>
          </form>
        </Modal>
      )}
    </div>
  );
};
