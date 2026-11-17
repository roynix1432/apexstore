import React, { useEffect, useState } from 'react';
import { orderApi } from '../services/api';
import { Button } from '../components/ui/Button';
import {
  CheckCircle2,
  Package,
  Download,
  Key,
  Truck,
  ArrowRight,
  ShieldCheck,
  ExternalLink,
} from 'lucide-react';

interface OrderConfirmationPageProps {
  orderId: string;
  onNavigate: (page: string, params?: Record<string, string>) => void;
}

export const OrderConfirmationPage: React.FC<OrderConfirmationPageProps> = ({ orderId, onNavigate }) => {
  const [order, setOrder] = useState<any>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    if (orderId) {
      orderApi
        .getById(orderId)
        .then((res) => {
          if (res.data.success) {
            setOrder(res.data.data);
          }
        })
        .catch((err) => console.error(err))
        .finally(() => setIsLoading(false));
    }
  }, [orderId]);

  if (isLoading) {
    return (
      <div className="max-w-xl mx-auto px-4 py-20 text-center text-slate-500">
        <div className="inline-block animate-spin w-8 h-8 border-2 border-brand-600 border-t-transparent rounded-full mb-3" />
        <p className="text-sm font-medium">Retrieving verified order receipt...</p>
      </div>
    );
  }

  if (!order) {
    return (
      <div className="max-w-xl mx-auto px-4 py-20 text-center">
        <h2 className="text-xl font-bold text-slate-900 mb-2">Order Receipt Unavailable</h2>
        <p className="text-xs text-slate-500 mb-6">Could not load the requested order details.</p>
        <Button variant="primary" onClick={() => onNavigate('home')}>
          Return to Store
        </Button>
      </div>
    );
  }

  const digitalItems = order.items.filter((i: any) => i.isDigital);
  const physicalItems = order.items.filter((i: any) => !i.isDigital);

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12 space-y-8">
      {/* Success Hero Card */}
      <div className="bg-white rounded-2xl border border-slate-200 p-8 sm:p-10 text-center space-y-4 shadow-subtle">
        <div className="w-16 h-16 rounded-full bg-emerald-50 text-emerald-600 flex items-center justify-center mx-auto">
          <CheckCircle2 className="w-10 h-10 stroke-[2.2]" />
        </div>

        <div>
          <span className="text-xs font-bold text-emerald-700 bg-emerald-50 px-3 py-1 rounded-full uppercase tracking-wider">
            Payment Captured & Verified
          </span>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight mt-3">
            Thank you for your order!
          </h1>
          <p className="text-sm text-slate-500 mt-1 max-w-md mx-auto">
            Order <strong className="text-slate-900 font-mono">{order.orderNumber}</strong> has been
            confirmed. A copy of the receipt has been emailed to {order.customerEmail}.
          </p>
        </div>

        <div className="pt-2 flex flex-wrap justify-center gap-3">
          <Button
            variant="secondary"
            size="sm"
            onClick={() => onNavigate('account', { tab: 'orders' })}
            leftIcon={<Package className="w-4 h-4" />}
          >
            Track in My Orders
          </Button>
          <Button
            variant="primary"
            size="sm"
            onClick={() => onNavigate('shop')}
            rightIcon={<ArrowRight className="w-4 h-4" />}
          >
            Continue Shopping
          </Button>
        </div>
      </div>

      {/* Digital Assets & License Keys Card (if digital items present) */}
      {digitalItems.length > 0 && (
        <div className="bg-gradient-to-br from-blue-50/70 to-indigo-50/70 rounded-2xl border border-blue-200 p-6 sm:p-8 space-y-6">
          <div className="flex items-start justify-between">
            <div>
              <span className="text-[10px] font-bold uppercase tracking-wider text-blue-700 bg-blue-100 px-2 py-0.5 rounded">
                INSTANT DIGITAL VAULT
              </span>
              <h2 className="text-lg font-bold text-slate-900 mt-1">Your Digital Products & Keys</h2>
              <p className="text-xs text-slate-600 mt-0.5">
                Download your software package and activate using your cryptographic license key.
              </p>
            </div>
            <ShieldCheck className="w-6 h-6 text-blue-600 shrink-0" />
          </div>

          <div className="space-y-4">
            {digitalItems.map((item: any) => {
              const license = item.digitalLicense;
              return (
                <div
                  key={item.id}
                  className="bg-white rounded-xl border border-blue-100 p-5 space-y-4 shadow-subtle"
                >
                  <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                    <div>
                      <h3 className="text-sm font-bold text-slate-900">{item.title}</h3>
                      <p className="text-xs text-slate-500">Version: 2.4 Production Release</p>
                    </div>

                    {/* Download button using token */}
                    {order.downloadPermissions && order.downloadPermissions.length > 0 && (
                      <a
                        href={`/api/digital/download/${order.downloadPermissions[0].token}`}
                        target="_blank"
                        rel="noreferrer"
                        className="inline-flex items-center gap-1.5 px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg text-xs font-semibold shadow-sm transition-colors"
                      >
                        <Download className="w-3.5 h-3.5" />
                        <span>Download Asset (.ZIP)</span>
                      </a>
                    )}
                  </div>

                  {/* License Key Box */}
                  {license && (
                    <div className="p-3 bg-slate-50 rounded-lg border border-slate-200 flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                      <div className="flex items-center gap-2">
                        <Key className="w-4 h-4 text-amber-600 shrink-0" />
                        <span className="text-xs text-slate-600 font-medium">License Key:</span>
                        <code className="text-xs font-mono font-bold text-slate-900 bg-white px-2 py-1 rounded border border-slate-200 select-all">
                          {license.licenseKey}
                        </code>
                      </div>
                      <span className="text-[11px] font-semibold text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded border border-emerald-200 self-start sm:self-auto">
                        Status: ACTIVE ({license.activationLimit} seats)
                      </span>
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* Order Details & Summary Breakdown */}
      <div className="bg-white rounded-2xl border border-slate-200 p-6 sm:p-8 space-y-6 shadow-subtle">
        <h2 className="text-base font-bold text-slate-900 border-b border-slate-100 pb-3">
          Order Summary & Receipt
        </h2>

        {/* Items Table */}
        <div className="divide-y divide-slate-100">
          {order.items.map((item: any) => (
            <div key={item.id} className="py-3 flex justify-between items-center text-xs">
              <div>
                <p className="font-semibold text-slate-900">{item.title}</p>
                <p className="text-slate-500">
                  {item.variantTitle !== 'Standard' && item.variantTitle} (Qty: {item.quantity})
                </p>
              </div>
              <span className="font-semibold text-slate-900">
                ₹{item.total.toLocaleString('en-IN')}
              </span>
            </div>
          ))}
        </div>

        {/* Pricing Rows */}
        <div className="pt-4 border-t border-slate-100 space-y-2 text-xs text-slate-600">
          <div className="flex justify-between">
            <span>Subtotal</span>
            <span>₹{order.subtotal.toLocaleString('en-IN')}</span>
          </div>
          {order.discountAmount > 0 && (
            <div className="flex justify-between text-emerald-600 font-semibold">
              <span>Discount</span>
              <span>-₹{order.discountAmount.toLocaleString('en-IN')}</span>
            </div>
          )}
          <div className="flex justify-between">
            <span>GST (18%)</span>
            <span>₹{order.taxAmount.toLocaleString('en-IN')}</span>
          </div>
          <div className="flex justify-between">
            <span>Shipping</span>
            <span>{order.shippingAmount === 0 ? 'FREE' : `₹${order.shippingAmount}`}</span>
          </div>
          <div className="flex justify-between text-base font-extrabold text-slate-900 pt-2 border-t border-slate-200">
            <span>Amount Paid</span>
            <span>₹{order.totalAmount.toLocaleString('en-IN')}</span>
          </div>
        </div>

        {/* Shipping details if physical */}
        {order.shippingAddressSnapshot && (
          <div className="pt-4 border-t border-slate-100 text-xs text-slate-600">
            <h4 className="font-bold text-slate-900 mb-1.5 flex items-center gap-1.5">
              <Truck className="w-4 h-4 text-slate-500" />
              <span>Shipping Destination</span>
            </h4>
            <p className="font-medium text-slate-800">{order.shippingAddressSnapshot.fullName}</p>
            <p>{order.shippingAddressSnapshot.addressLine1}</p>
            {order.shippingAddressSnapshot.addressLine2 && <p>{order.shippingAddressSnapshot.addressLine2}</p>}
            <p>
              {order.shippingAddressSnapshot.city}, {order.shippingAddressSnapshot.state} -{' '}
              {order.shippingAddressSnapshot.postalCode}
            </p>
            <p>Phone: {order.shippingAddressSnapshot.phone}</p>
          </div>
        )}
      </div>
    </div>
  );
};
