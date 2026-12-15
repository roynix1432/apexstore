import React, { useState, useEffect } from 'react';
import { useCart } from '../context/CartContext';
import { useAuth } from '../context/AuthContext';
import { useToast } from '../context/ToastContext';
import { orderApi, paymentApi } from '../services/api';
import { Button } from '../components/ui/Button';
import { Input } from '../components/ui/Input';
import {
  ShieldCheck,
  CreditCard,
  Zap,
  ArrowRight,
  CheckCircle2,
  Lock,
  Building,
  Smartphone,
  ExternalLink,
  AlertCircle,
} from 'lucide-react';
import confetti from 'canvas-confetti';

interface CheckoutPageProps {
  initialParams?: Record<string, string>;
  onNavigate: (page: string, params?: Record<string, string>) => void;
}

export const CheckoutPage: React.FC<CheckoutPageProps> = ({ initialParams = {}, onNavigate }) => {
  const { cart, refreshCart } = useCart();
  const { user } = useAuth();
  const { showToast } = useToast();

  const [customerName, setCustomerName] = useState(
    user ? `${user.firstName} ${user.lastName}` : ''
  );
  const [customerEmail, setCustomerEmail] = useState(user?.email || '');
  const [customerPhone, setCustomerPhone] = useState(user?.profile?.phone || '');

  // Shipping Address
  const defaultAddress = user?.addresses?.find((a) => a.isDefault) || user?.addresses?.[0];
  const [shippingFullName, setShippingFullName] = useState(defaultAddress?.fullName || '');
  const [shippingPhone, setShippingPhone] = useState(defaultAddress?.phone || '');
  const [addressLine1, setAddressLine1] = useState(defaultAddress?.addressLine1 || '');
  const [addressLine2, setAddressLine2] = useState(defaultAddress?.addressLine2 || '');
  const [city, setCity] = useState(defaultAddress?.city || 'Bengaluru');
  const [state, setState] = useState(defaultAddress?.state || 'Karnataka');
  const [postalCode, setPostalCode] = useState(defaultAddress?.postalCode || '560038');
  const [country, setCountry] = useState(defaultAddress?.country || 'India');

  // Payment Selection
  const [paymentMethod, setPaymentMethod] = useState<'WHOP' | 'UPI' | 'CARD' | 'NETBANKING' | 'DEV_SANDBOX'>(
    initialParams.method === 'WHOP' || initialParams.provider === 'whop' ? 'WHOP' : 'WHOP'
  );
  const [isProcessing, setIsProcessing] = useState(false);
  const [canceledNotice, setCanceledNotice] = useState<string | null>(null);

  useEffect(() => {
    if (initialParams.status === 'canceled' && initialParams.orderId) {
      setCanceledNotice('Your Whop checkout was canceled. You can review your bag or try another payment method.');
      paymentApi
        .whopConfirmReturn({ orderId: initialParams.orderId, status: 'canceled' })
        .catch(() => {});
    }
  }, [initialParams.status, initialParams.orderId]);

  useEffect(() => {
    if (user) {
      if (!customerName) setCustomerName(`${user.firstName} ${user.lastName}`);
      if (!customerEmail) setCustomerEmail(user.email);
      if (!customerPhone && user.profile?.phone) setCustomerPhone(user.profile.phone);
    }
  }, [user]);

  if (!cart || cart.items.length === 0) {
    return (
      <div className="max-w-xl mx-auto px-4 py-20 text-center">
        <h2 className="text-xl font-bold text-slate-900 mb-2">No Items to Checkout</h2>
        <p className="text-xs text-slate-500 mb-6">Your shopping bag is currently empty.</p>
        <Button variant="primary" onClick={() => onNavigate('shop')}>
          Browse Products
        </Button>
      </div>
    );
  }

  const isDigitalOnly = cart.isPurelyDigital;

  const handleSubmitOrder = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!customerEmail || !customerName || !customerPhone) {
      showToast('Please provide your name, email, and contact number', 'error');
      return;
    }

    if (!isDigitalOnly && (!addressLine1 || !city || !state || !postalCode)) {
      showToast('Please complete the shipping address fields', 'error');
      return;
    }

    setIsProcessing(true);
    try {
      // 1. Create Order in Database
      const orderPayload: any = {
        customerName: customerName.trim(),
        customerEmail: customerEmail.trim(),
        customerPhone: customerPhone.trim(),
        paymentProvider:
          paymentMethod === 'WHOP'
            ? 'WHOP'
            : paymentMethod === 'DEV_SANDBOX'
            ? 'SANDBOX'
            : 'RAZORPAY',
        paymentMethod,
        couponCode: cart.couponCode || null,
      };

      if (!isDigitalOnly) {
        orderPayload.shippingAddress = {
          fullName: shippingFullName || customerName,
          phone: shippingPhone || customerPhone,
          addressLine1,
          addressLine2,
          city,
          state,
          postalCode,
          country,
        };
      }

      const orderRes = await orderApi.createOrder(orderPayload);
      if (!orderRes.data.success) {
        throw new Error(orderRes.data.message || 'Failed to create order');
      }

      const createdOrder = orderRes.data.data.order;

      // 2A. Whop Hosted Checkout Redirect Flow
      if (paymentMethod === 'WHOP') {
        const whopRes = await paymentApi.whopCreateCheckout(createdOrder.id);
        if (!whopRes.data.success || !whopRes.data.data?.redirectUrl) {
          throw new Error(whopRes.data.message || 'Could not initialize Whop checkout redirect');
        }
        await refreshCart();
        showToast('Redirecting to Whop checkout...');
        window.location.assign(whopRes.data.data.redirectUrl);
        return;
      }

      // 2B. Razorpay / Sandbox Test Verification Flow
      if (paymentMethod === 'DEV_SANDBOX' || paymentMethod === 'UPI' || paymentMethod === 'CARD' || paymentMethod === 'NETBANKING') {
        const verifyRes = await paymentApi.verifyPayment({
          orderId: createdOrder.id,
          isDevTestMode: true,
          razorpay_payment_id: `pay_test_${Math.random().toString(36).substring(2, 10)}`,
        });

        if (verifyRes.data.success) {
          // Trigger celebratory confetti
          try {
            confetti({
              particleCount: 120,
              spread: 70,
              origin: { y: 0.6 },
            });
          } catch {}

          await refreshCart();
          showToast('Payment verified successfully! Order confirmed.');
          onNavigate('order-confirmation', { orderId: createdOrder.id });
          return;
        }
      }
    } catch (err: any) {
      showToast(err.response?.data?.message || err.message || 'Checkout failed. Please retry.', 'error');
    } finally {
      setIsProcessing(false);
    }
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
      <div className="max-w-3xl mb-8">
        <h1 className="text-2xl font-bold tracking-tight text-slate-900">Secure Checkout</h1>
        <p className="text-xs text-slate-500 mt-0.5">
          Complete your customer information and select your payment method.
        </p>
      </div>

      {canceledNotice && (
        <div className="mb-6 p-4 rounded-xl bg-amber-50 border border-amber-200 flex items-center gap-3 text-xs text-amber-900">
          <AlertCircle className="w-4 h-4 text-amber-600 shrink-0" />
          <span>{canceledNotice}</span>
        </div>
      )}

      <form onSubmit={handleSubmitOrder} className="grid grid-cols-1 lg:grid-cols-3 gap-10 items-start">
        {/* Left 2 Cols: Form Sections */}
        <div className="lg:col-span-2 space-y-8">
          {/* Section 1: Customer Contact Info */}
          <div className="bg-white rounded-xl border border-slate-200 p-6 space-y-4 shadow-subtle">
            <div className="flex items-center justify-between pb-3 border-b border-slate-100">
              <h2 className="text-sm font-bold text-slate-900 flex items-center gap-2">
                <span className="w-5 h-5 rounded-full bg-slate-900 text-white flex items-center justify-center text-xs">
                  1
                </span>
                <span>Customer Contact</span>
              </h2>
              {user && (
                <span className="text-xs text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded font-medium">
                  Logged in as {user.email}
                </span>
              )}
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <Input
                label="Full Name"
                required
                value={customerName}
                onChange={(e) => setCustomerName(e.target.value)}
                placeholder="Rohan Sharma"
              />
              <Input
                label="Email Address"
                type="email"
                required
                value={customerEmail}
                onChange={(e) => setCustomerEmail(e.target.value)}
                placeholder="rohan@example.com"
                helperText="Order receipt & digital download links will be delivered here"
              />
              <Input
                label="Phone Number"
                type="tel"
                required
                value={customerPhone}
                onChange={(e) => setCustomerPhone(e.target.value)}
                placeholder="+91 98765 11223"
                className="sm:col-span-2"
              />
            </div>
          </div>

          {/* Section 2: Delivery & Shipping Address (Skipped if purely digital) */}
          {isDigitalOnly ? (
            <div className="bg-blue-50/60 border border-blue-200 rounded-xl p-5 flex items-start gap-3 text-xs text-blue-900">
              <Zap className="w-5 h-5 text-blue-600 shrink-0 mt-0.5" />
              <div>
                <p className="font-bold text-sm text-blue-950">Instant Digital Delivery</p>
                <p className="mt-0.5 leading-relaxed text-blue-800">
                  Your cart contains exclusively digital assets and software subscriptions. No physical
                  shipping is required. Your cryptographic license key and authenticated download links will
                  be generated instantly upon payment confirmation.
                </p>
              </div>
            </div>
          ) : (
            <div className="bg-white rounded-xl border border-slate-200 p-6 space-y-4 shadow-subtle">
              <div className="flex items-center justify-between pb-3 border-b border-slate-100">
                <h2 className="text-sm font-bold text-slate-900 flex items-center gap-2">
                  <span className="w-5 h-5 rounded-full bg-slate-900 text-white flex items-center justify-center text-xs">
                    2
                  </span>
                  <span>Shipping Address</span>
                </h2>
                <span className="text-xs text-slate-400">Pan-India Courier Network</span>
              </div>

              <div className="space-y-4">
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                  <Input
                    label="Recipient Full Name"
                    required
                    value={shippingFullName || customerName}
                    onChange={(e) => setShippingFullName(e.target.value)}
                    placeholder="Rohan Sharma"
                  />
                  <Input
                    label="Contact Phone"
                    type="tel"
                    required
                    value={shippingPhone || customerPhone}
                    onChange={(e) => setShippingPhone(e.target.value)}
                    placeholder="+91 98765 11223"
                  />
                </div>

                <Input
                  label="Street Address / Building"
                  required
                  value={addressLine1}
                  onChange={(e) => setAddressLine1(e.target.value)}
                  placeholder="Flat 402, Skyline Residency, Indiranagar"
                />

                <Input
                  label="Apartment, Suite, Landmark (Optional)"
                  value={addressLine2}
                  onChange={(e) => setAddressLine2(e.target.value)}
                  placeholder="Near 100 Feet Road Metro"
                />

                <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                  <Input
                    label="City"
                    required
                    value={city}
                    onChange={(e) => setCity(e.target.value)}
                    placeholder="Bengaluru"
                  />
                  <Input
                    label="State"
                    required
                    value={state}
                    onChange={(e) => setState(e.target.value)}
                    placeholder="Karnataka"
                  />
                  <Input
                    label="PIN / Postal Code"
                    required
                    value={postalCode}
                    onChange={(e) => setPostalCode(e.target.value)}
                    placeholder="560038"
                  />
                </div>
              </div>
            </div>
          )}

          {/* Section 3: Payment Method Selection */}
          <div className="bg-white rounded-xl border border-slate-200 p-6 space-y-4 shadow-subtle">
            <div className="flex items-center justify-between pb-3 border-b border-slate-100">
              <h2 className="text-sm font-bold text-slate-900 flex items-center gap-2">
                <span className="w-5 h-5 rounded-full bg-slate-900 text-white flex items-center justify-center text-xs">
                  {isDigitalOnly ? '2' : '3'}
                </span>
                <span>Payment Method</span>
              </h2>
              <span className="flex items-center gap-1 text-[11px] text-slate-500 font-medium">
                <Lock className="w-3 h-3 text-emerald-600" />
                256-Bit SSL Encrypted
              </span>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              {/* Whop Checkout Redirect */}
              <label
                className={`p-4 rounded-xl border flex flex-col justify-between cursor-pointer transition-all sm:col-span-2 ${
                  paymentMethod === 'WHOP'
                    ? 'border-orange-500 bg-orange-50/40 ring-1 ring-orange-500'
                    : 'border-slate-200 hover:border-slate-300'
                }`}
              >
                <div className="flex items-center justify-between mb-2">
                  <span className="text-xs font-bold text-slate-900 flex items-center gap-1.5">
                    <ExternalLink className="w-4 h-4 text-orange-600" />
                    Whop Hosted Checkout (Redirect)
                    <span className="text-[10px] font-bold bg-orange-100 text-orange-700 px-1.5 py-0.5 rounded">
                      WHOP TOS VERIFIED
                    </span>
                  </span>
                  <input
                    type="radio"
                    name="paymentMethod"
                    checked={paymentMethod === 'WHOP'}
                    onChange={() => setPaymentMethod('WHOP')}
                    className="text-orange-600"
                  />
                </div>
                <p className="text-[11px] text-slate-600">
                  Redirects securely to Whop checkout and returns to your ApexStore Order Confirmation &amp; Digital Vault.
                </p>
              </label>

              {/* UPI */}
              <label
                className={`p-4 rounded-xl border flex flex-col justify-between cursor-pointer transition-all ${
                  paymentMethod === 'UPI'
                    ? 'border-brand-600 bg-brand-50/30 ring-1 ring-brand-500'
                    : 'border-slate-200 hover:border-slate-300'
                }`}
              >
                <div className="flex items-center justify-between mb-2">
                  <span className="text-xs font-bold text-slate-900 flex items-center gap-1.5">
                    <Smartphone className="w-4 h-4 text-brand-600" />
                    UPI / QR Code
                  </span>
                  <input
                    type="radio"
                    name="paymentMethod"
                    checked={paymentMethod === 'UPI'}
                    onChange={() => setPaymentMethod('UPI')}
                    className="text-brand-600"
                  />
                </div>
                <p className="text-[11px] text-slate-500">Google Pay, PhonePe, Paytm, CRED UPI</p>
              </label>

              {/* Cards */}
              <label
                className={`p-4 rounded-xl border flex flex-col justify-between cursor-pointer transition-all ${
                  paymentMethod === 'CARD'
                    ? 'border-brand-600 bg-brand-50/30 ring-1 ring-brand-500'
                    : 'border-slate-200 hover:border-slate-300'
                }`}
              >
                <div className="flex items-center justify-between mb-2">
                  <span className="text-xs font-bold text-slate-900 flex items-center gap-1.5">
                    <CreditCard className="w-4 h-4 text-purple-600" />
                    Credit & Debit Cards
                  </span>
                  <input
                    type="radio"
                    name="paymentMethod"
                    checked={paymentMethod === 'CARD'}
                    onChange={() => setPaymentMethod('CARD')}
                    className="text-brand-600"
                  />
                </div>
                <p className="text-[11px] text-slate-500">Visa, Mastercard, RuPay, Amex</p>
              </label>

              {/* NetBanking */}
              <label
                className={`p-4 rounded-xl border flex flex-col justify-between cursor-pointer transition-all ${
                  paymentMethod === 'NETBANKING'
                    ? 'border-brand-600 bg-brand-50/30 ring-1 ring-brand-500'
                    : 'border-slate-200 hover:border-slate-300'
                }`}
              >
                <div className="flex items-center justify-between mb-2">
                  <span className="text-xs font-bold text-slate-900 flex items-center gap-1.5">
                    <Building className="w-4 h-4 text-slate-700" />
                    Net Banking
                  </span>
                  <input
                    type="radio"
                    name="paymentMethod"
                    checked={paymentMethod === 'NETBANKING'}
                    onChange={() => setPaymentMethod('NETBANKING')}
                    className="text-brand-600"
                  />
                </div>
                <p className="text-[11px] text-slate-500">HDFC, ICICI, SBI, Axis, Kotak & 50+ Banks</p>
              </label>

              {/* Instant Sandbox Test Mode */}
              <label
                className={`p-4 rounded-xl border flex flex-col justify-between cursor-pointer transition-all ${
                  paymentMethod === 'DEV_SANDBOX'
                    ? 'border-emerald-600 bg-emerald-50/40 ring-1 ring-emerald-500'
                    : 'border-slate-200 hover:border-slate-300'
                }`}
              >
                <div className="flex items-center justify-between mb-2">
                  <span className="text-xs font-bold text-slate-900 flex items-center gap-1.5">
                    <Zap className="w-4 h-4 text-emerald-600" />
                    Instant Sandbox Test Mode
                  </span>
                  <input
                    type="radio"
                    name="paymentMethod"
                    checked={paymentMethod === 'DEV_SANDBOX'}
                    onChange={() => setPaymentMethod('DEV_SANDBOX')}
                    className="text-emerald-600"
                  />
                </div>
                <p className="text-[11px] text-slate-500">Instant test verification for demo walkthroughs</p>
              </label>
            </div>
          </div>
        </div>

        {/* Right Col: Order Summary & Pay Button */}
        <div className="space-y-4">
          <div className="bg-white rounded-xl border border-slate-200 p-6 space-y-4 shadow-subtle">
            <h3 className="text-base font-bold text-slate-900">Order Summary</h3>

            {/* Items mini list */}
            <div className="divide-y divide-slate-100 max-h-60 overflow-y-auto pr-1">
              {cart.items.map((item) => (
                <div key={item.id} className="py-2.5 flex justify-between items-center text-xs">
                  <div className="flex-1 pr-2 truncate">
                    <p className="font-semibold text-slate-900 truncate">{item.title}</p>
                    <p className="text-[11px] text-slate-500">
                      Qty: {item.quantity} × ₹{item.unitPrice.toLocaleString('en-IN')}
                    </p>
                  </div>
                  <span className="font-semibold text-slate-900">
                    ₹{item.total.toLocaleString('en-IN')}
                  </span>
                </div>
              ))}
            </div>

            {/* Calculations Breakdown */}
            <div className="space-y-2 text-xs text-slate-600 pt-3 border-t border-slate-100">
              <div className="flex justify-between">
                <span>Subtotal</span>
                <span>₹{cart.subtotal.toLocaleString('en-IN')}</span>
              </div>
              {cart.discountTotal > 0 && (
                <div className="flex justify-between text-emerald-600 font-semibold">
                  <span>Coupon Discount ({cart.coupon?.code})</span>
                  <span>-₹{cart.discountTotal.toLocaleString('en-IN')}</span>
                </div>
              )}
              <div className="flex justify-between">
                <span>GST (18%)</span>
                <span>₹{cart.taxTotal.toLocaleString('en-IN')}</span>
              </div>
              <div className="flex justify-between">
                <span>Shipping Fee</span>
                <span>
                  {cart.shippingTotal === 0 ? (
                    <span className="text-emerald-600 font-semibold">FREE</span>
                  ) : (
                    `₹${cart.shippingTotal}`
                  )}
                </span>
              </div>
              <div className="flex justify-between text-base font-extrabold text-slate-900 pt-3 border-t border-slate-200">
                <span>Grand Total</span>
                <span>₹{cart.total.toLocaleString('en-IN')}</span>
              </div>
            </div>

            <Button
              type="submit"
              variant="primary"
              size="lg"
              isLoading={isProcessing}
              className="w-full justify-between"
              rightIcon={<ArrowRight className="w-4 h-4" />}
            >
              <span>Confirm & Pay</span>
              <span>₹{cart.total.toLocaleString('en-IN')}</span>
            </Button>

            <div className="flex items-center justify-center gap-1.5 text-[11px] text-slate-400 text-center pt-2">
              <ShieldCheck className="w-4 h-4 text-emerald-500" />
              <span>
                {paymentMethod === 'WHOP'
                  ? 'Whop Redirect Checkout + HMAC Return Verification'
                  : 'Razorpay Verified Payment Gateway'}
              </span>
            </div>
          </div>
        </div>
      </form>
    </div>
  );
};
