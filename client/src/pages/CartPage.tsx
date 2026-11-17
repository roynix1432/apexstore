import React, { useState } from 'react';
import { useCart } from '../context/CartContext';
import { Button } from '../components/ui/Button';
import { Trash2, Plus, Minus, Tag, ArrowRight, ShoppingBag, Check, Truck } from 'lucide-react';

interface CartPageProps {
  onNavigate: (page: string, params?: Record<string, string>) => void;
}

export const CartPage: React.FC<CartPageProps> = ({ onNavigate }) => {
  const { cart, updateQuantity, removeItem, applyCoupon, removeCoupon } = useCart();
  const [couponInput, setCouponInput] = useState('');
  const [isApplying, setIsApplying] = useState(false);

  const handleApplyCoupon = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!couponInput.trim()) return;
    setIsApplying(true);
    const success = await applyCoupon(couponInput.trim());
    setIsApplying(false);
    if (success) {
      setCouponInput('');
    }
  };

  if (!cart || cart.items.length === 0) {
    return (
      <div className="max-w-2xl mx-auto px-4 py-20 text-center">
        <div className="w-16 h-16 rounded-full bg-slate-100 flex items-center justify-center text-slate-400 mx-auto mb-4">
          <ShoppingBag className="w-8 h-8 stroke-1" />
        </div>
        <h2 className="text-xl font-bold text-slate-900 mb-2">Your Shopping Bag is Empty</h2>
        <p className="text-xs text-slate-500 max-w-sm mx-auto mb-6">
          Your bag is currently empty. Explore our universal collections across electronics, apparel, and software.
        </p>
        <Button variant="primary" onClick={() => onNavigate('shop')}>
          Start Shopping
        </Button>
      </div>
    );
  }

  const freeShippingThreshold = 999;
  const isFreeShipping = cart.isPurelyDigital || cart.subtotal >= freeShippingThreshold;
  const remainingForFreeShipping = Math.max(0, freeShippingThreshold - cart.subtotal);
  const freeShippingPercent = Math.min(100, Math.round((cart.subtotal / freeShippingThreshold) * 100));

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-8">
      <div>
        <h1 className="text-2xl font-bold tracking-tight text-slate-900">
          Shopping Bag ({cart.items.reduce((sum, i) => sum + i.quantity, 0)} items)
        </h1>
        <p className="text-xs text-slate-500 mt-0.5">
          Review your selected items before proceeding to secure payment.
        </p>
      </div>

      {/* Free Shipping Progress Indicator for physical items */}
      {!cart.isPurelyDigital && (
        <div className="bg-slate-50 border border-slate-200/80 rounded-xl p-4">
          <div className="flex items-center justify-between text-xs font-semibold mb-2">
            <span className="flex items-center gap-1.5 text-slate-800">
              <Truck className="w-4 h-4 text-brand-600" />
              {isFreeShipping ? (
                <span className="text-emerald-700 font-bold">You have unlocked FREE Express Delivery!</span>
              ) : (
                <span>
                  Add ₹{remainingForFreeShipping.toLocaleString('en-IN')} more to unlock{' '}
                  <strong className="text-brand-600">FREE Express Shipping</strong>
                </span>
              )}
            </span>
            <span className="text-slate-500">{freeShippingPercent}%</span>
          </div>
          <div className="w-full h-2 bg-slate-200 rounded-full overflow-hidden">
            <div
              className="h-full bg-brand-600 rounded-full transition-all duration-300"
              style={{ width: `${freeShippingPercent}%` }}
            />
          </div>
        </div>
      )}

      {/* Main Grid: Items Table & Checkout Summary Box */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8 items-start">
        {/* Left 2 Cols: Cart Items List */}
        <div className="lg:col-span-2 bg-white rounded-xl border border-slate-200 overflow-hidden divide-y divide-slate-100">
          {cart.items.map((item) => (
            <div key={item.id} className="p-5 flex gap-4 items-start sm:items-center">
              <div className="w-20 h-20 sm:w-24 sm:h-24 rounded-lg bg-slate-100 overflow-hidden shrink-0 border border-slate-200/60">
                {item.thumbnail ? (
                  <img
                    src={item.thumbnail}
                    alt={item.title}
                    className="w-full h-full object-cover object-center"
                  />
                ) : (
                  <div className="w-full h-full flex items-center justify-center text-slate-400">
                    <ShoppingBag className="w-6 h-6" />
                  </div>
                )}
              </div>

              <div className="flex-1 min-w-0 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                <div>
                  <h3
                    onClick={() => onNavigate('product-detail', { slug: item.productId })}
                    className="text-sm font-semibold text-slate-900 hover:text-brand-600 cursor-pointer transition-colors"
                  >
                    {item.title}
                  </h3>
                  <div className="flex items-center gap-2 text-xs text-slate-500 mt-1">
                    <span>{item.variantTitle !== 'Standard' ? item.variantTitle : 'Standard'}</span>
                    <span>•</span>
                    <span className="font-mono">{item.sku}</span>
                    {item.productType === 'DIGITAL' && (
                      <span className="text-[10px] font-bold bg-blue-50 text-blue-700 px-1.5 py-0.5 rounded">
                        DIGITAL
                      </span>
                    )}
                  </div>
                  <span className="text-xs text-slate-700 font-semibold block sm:hidden mt-2">
                    ₹{item.unitPrice.toLocaleString('en-IN')} each
                  </span>
                </div>

                <div className="flex items-center justify-between sm:justify-end gap-6">
                  {/* Quantity selector */}
                  <div className="flex items-center border border-slate-200 rounded-md bg-white">
                    <button
                      onClick={() => updateQuantity(item.id, Math.max(1, item.quantity - 1))}
                      disabled={item.quantity <= 1}
                      className="p-1.5 text-slate-500 hover:text-slate-900 disabled:opacity-30"
                      aria-label="Decrease quantity"
                    >
                      <Minus className="w-3.5 h-3.5" />
                    </button>
                    <span className="w-8 text-center text-xs font-semibold text-slate-800">
                      {item.quantity}
                    </span>
                    <button
                      onClick={() => updateQuantity(item.id, item.quantity + 1)}
                      className="p-1.5 text-slate-500 hover:text-slate-900"
                      aria-label="Increase quantity"
                    >
                      <Plus className="w-3.5 h-3.5" />
                    </button>
                  </div>

                  {/* Subtotal */}
                  <span className="text-sm font-bold text-slate-900 w-24 text-right">
                    ₹{item.total.toLocaleString('en-IN')}
                  </span>

                  {/* Delete button */}
                  <button
                    onClick={() => removeItem(item.id)}
                    className="p-1.5 text-slate-400 hover:text-rose-600 transition-colors"
                    aria-label="Remove item"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>

        {/* Right Col: Order Breakdown & Checkout Box */}
        <div className="space-y-4">
          <div className="bg-white rounded-xl border border-slate-200 p-6 space-y-4 shadow-subtle">
            <h2 className="text-base font-bold text-slate-900">Order Summary</h2>

            {/* Coupon Box */}
            {cart.coupon ? (
              <div className="flex items-center justify-between p-3 bg-emerald-50 border border-emerald-200 rounded-lg text-xs">
                <div className="flex items-center gap-2 text-emerald-800 font-medium">
                  <Check className="w-4 h-4 text-emerald-600" />
                  <span>
                    Coupon <strong>{cart.coupon.code}</strong> applied (-₹
                    {cart.discountTotal.toLocaleString('en-IN')})
                  </span>
                </div>
                <button
                  onClick={removeCoupon}
                  className="text-emerald-700 hover:text-emerald-900 font-semibold underline text-xs"
                >
                  Remove
                </button>
              </div>
            ) : (
              <form onSubmit={handleApplyCoupon} className="flex gap-2">
                <div className="relative flex-1">
                  <Tag className="w-3.5 h-3.5 absolute left-3 top-3 text-slate-400" />
                  <input
                    type="text"
                    value={couponInput}
                    onChange={(e) => setCouponInput(e.target.value)}
                    placeholder="Coupon code"
                    className="w-full text-xs h-9 pl-9 pr-3 uppercase font-medium bg-slate-50 border border-slate-200 rounded-lg focus:outline-none focus:ring-1 focus:ring-brand-500"
                  />
                </div>
                <Button type="submit" variant="secondary" size="sm" isLoading={isApplying}>
                  Apply
                </Button>
              </form>
            )}

            {/* Financial Rows */}
            <div className="space-y-2 text-xs text-slate-600 pt-2 border-t border-slate-100">
              <div className="flex justify-between">
                <span>Subtotal</span>
                <span>₹{cart.subtotal.toLocaleString('en-IN')}</span>
              </div>
              {cart.discountTotal > 0 && (
                <div className="flex justify-between text-emerald-600 font-semibold">
                  <span>Promotional Discount</span>
                  <span>-₹{cart.discountTotal.toLocaleString('en-IN')}</span>
                </div>
              )}
              <div className="flex justify-between">
                <span>Estimated GST (18%)</span>
                <span>₹{cart.taxTotal.toLocaleString('en-IN')}</span>
              </div>
              <div className="flex justify-between">
                <span>Shipping</span>
                <span>
                  {cart.shippingTotal === 0 ? (
                    <span className="text-emerald-600 font-semibold">FREE</span>
                  ) : (
                    `₹${cart.shippingTotal}`
                  )}
                </span>
              </div>
              <div className="flex justify-between text-base font-extrabold text-slate-900 pt-3 border-t border-slate-200">
                <span>Total</span>
                <span>₹{cart.total.toLocaleString('en-IN')}</span>
              </div>
            </div>

            <Button
              variant="primary"
              size="lg"
              className="w-full justify-between"
              onClick={() => onNavigate('checkout')}
              rightIcon={<ArrowRight className="w-4 h-4" />}
            >
              <span>Proceed to Checkout</span>
              <span>₹{cart.total.toLocaleString('en-IN')}</span>
            </Button>
          </div>
        </div>
      </div>
    </div>
  );
};
