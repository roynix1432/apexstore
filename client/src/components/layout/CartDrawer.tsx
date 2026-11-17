import React, { useState } from 'react';
import { Drawer } from '../ui/Drawer';
import { useCart } from '../../context/CartContext';
import { Button } from '../ui/Button';
import { Trash2, Plus, Minus, Tag, ArrowRight, ShoppingBag, Check } from 'lucide-react';

interface CartDrawerProps {
  onNavigate: (page: string) => void;
}

export const CartDrawer: React.FC<CartDrawerProps> = ({ onNavigate }) => {
  const {
    cart,
    isDrawerOpen,
    setIsDrawerOpen,
    updateQuantity,
    removeItem,
    applyCoupon,
    removeCoupon,
  } = useCart();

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

  const handleCheckoutClick = () => {
    setIsDrawerOpen(false);
    onNavigate('checkout');
  };

  return (
    <Drawer
      isOpen={isDrawerOpen}
      onClose={() => setIsDrawerOpen(false)}
      title={`Shopping Bag (${cart?.items.reduce((acc, i) => acc + i.quantity, 0) || 0})`}
      maxWidth="max-w-md"
    >
      {!cart || cart.items.length === 0 ? (
        <div className="h-full flex flex-col items-center justify-center text-center py-16">
          <div className="w-16 h-16 rounded-full bg-slate-100 flex items-center justify-center text-slate-400 mb-4">
            <ShoppingBag className="w-8 h-8 stroke-1" />
          </div>
          <h3 className="text-base font-semibold text-slate-900 mb-1">Your bag is empty</h3>
          <p className="text-xs text-slate-500 max-w-xs mb-6">
            Explore our universal collection across physical hardware, fashion, and digital software.
          </p>
          <Button
            variant="secondary"
            onClick={() => {
              setIsDrawerOpen(false);
              onNavigate('shop');
            }}
          >
            Explore Catalog
          </Button>
        </div>
      ) : (
        <div className="flex flex-col h-full justify-between">
          {/* Cart Item List */}
          <div className="flex-1 divide-y divide-slate-100 overflow-y-auto pr-1">
            {cart.items.map((item) => (
              <div key={item.id} className="py-4 flex gap-3.5 items-start">
                <div className="w-20 h-20 bg-slate-100 rounded-lg overflow-hidden shrink-0 border border-slate-200/60">
                  {item.thumbnail ? (
                    <img
                      src={item.thumbnail}
                      alt={item.title}
                      className="w-full h-full object-cover object-center"
                    />
                  ) : (
                    <div className="w-full h-full flex items-center justify-center text-slate-300">
                      <ShoppingBag className="w-6 h-6" />
                    </div>
                  )}
                </div>

                <div className="flex-1 min-w-0">
                  <div className="flex justify-between items-start">
                    <h4 className="text-sm font-medium text-slate-900 truncate pr-2">
                      {item.title}
                    </h4>
                    <button
                      onClick={() => removeItem(item.id)}
                      className="text-slate-400 hover:text-rose-600 transition-colors p-1"
                      aria-label="Remove item"
                    >
                      <Trash2 className="w-4 h-4" />
                    </button>
                  </div>

                  <p className="text-xs text-slate-500 mt-0.5">
                    {item.variantTitle !== 'Standard' && item.variantTitle}
                    {item.productType === 'DIGITAL' && (
                      <span className="ml-1 text-[10px] font-semibold text-brand-600 bg-brand-50 px-1.5 py-0.5 rounded">
                        DIGITAL ASSET
                      </span>
                    )}
                  </p>

                  <div className="flex items-center justify-between mt-3">
                    {/* Quantity Selector */}
                    <div className="flex items-center border border-slate-200 rounded-md bg-white">
                      <button
                        onClick={() => updateQuantity(item.id, Math.max(1, item.quantity - 1))}
                        disabled={item.quantity <= 1}
                        className="p-1.5 text-slate-500 hover:text-slate-900 disabled:opacity-30 disabled:pointer-events-none"
                        aria-label="Decrease quantity"
                      >
                        <Minus className="w-3 h-3" />
                      </button>
                      <span className="w-8 text-center text-xs font-semibold text-slate-800">
                        {item.quantity}
                      </span>
                      <button
                        onClick={() => updateQuantity(item.id, item.quantity + 1)}
                        className="p-1.5 text-slate-500 hover:text-slate-900"
                        aria-label="Increase quantity"
                      >
                        <Plus className="w-3 h-3" />
                      </button>
                    </div>

                    <span className="text-sm font-semibold text-slate-900">
                      ₹{item.total.toLocaleString('en-IN')}
                    </span>
                  </div>
                </div>
              </div>
            ))}
          </div>

          {/* Coupon and Summary footer */}
          <div className="pt-4 border-t border-slate-200 mt-4 space-y-3 shrink-0">
            {/* Coupon Code Input */}
            {cart.coupon ? (
              <div className="flex items-center justify-between p-2.5 bg-emerald-50 border border-emerald-200 rounded-lg text-xs">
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
                    placeholder="Discount code (try APEX10)"
                    className="w-full text-xs h-9 pl-9 pr-3 uppercase font-medium bg-slate-50 border border-slate-200 rounded-lg focus:outline-none focus:ring-1 focus:ring-brand-500 focus:bg-white"
                  />
                </div>
                <Button
                  type="submit"
                  variant="secondary"
                  size="sm"
                  isLoading={isApplying}
                  disabled={!couponInput.trim()}
                >
                  Apply
                </Button>
              </form>
            )}

            {/* Calculations Breakdown */}
            <div className="space-y-1.5 text-xs text-slate-600 pt-1">
              <div className="flex justify-between">
                <span>Subtotal</span>
                <span>₹{cart.subtotal.toLocaleString('en-IN')}</span>
              </div>
              {cart.discountTotal > 0 && (
                <div className="flex justify-between text-emerald-600 font-medium">
                  <span>Discount</span>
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
                    <span className="text-emerald-600 font-medium">FREE</span>
                  ) : (
                    `₹${cart.shippingTotal}`
                  )}
                </span>
              </div>
              <div className="flex justify-between text-sm font-bold text-slate-900 pt-2 border-t border-slate-100">
                <span>Total Amount</span>
                <span>₹{cart.total.toLocaleString('en-IN')}</span>
              </div>
            </div>

            <Button
              variant="primary"
              size="lg"
              className="w-full justify-between"
              onClick={handleCheckoutClick}
              rightIcon={<ArrowRight className="w-4 h-4" />}
            >
              <span>Proceed to Checkout</span>
              <span>₹{cart.total.toLocaleString('en-IN')}</span>
            </Button>
          </div>
        </div>
      )}
    </Drawer>
  );
};
