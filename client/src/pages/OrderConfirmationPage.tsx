import React, { useEffect, useState } from 'react';
import { orderApi, paymentApi } from '../services/api';
import { useCart } from '../context/CartContext';
import { Button } from '../components/ui/Button';
import {
  CheckCircle2,
  Package,
  Download,
  Key,
  Truck,
  ArrowRight,
  ShieldCheck,
  AlertCircle,
  RefreshCw,
} from 'lucide-react';
import confetti from 'canvas-confetti';

interface OrderConfirmationPageProps {
  orderId: string;
  params?: Record<string, string>;
  onNavigate: (page: string, params?: Record<string, string>) => void;
}

export const OrderConfirmationPage: React.FC<OrderConfirmationPageProps> = ({
  orderId,
  params = {},
  onNavigate,
}) => {
  const { refreshCart } = useCart();
  const [order, setOrder] = useState<any>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isVerifyingPending, setIsVerifyingPending] = useState(false);
  const [returnError, setReturnError] = useState<string | null>(null);

  const returnPaymentId = params.payment_id || params.payment || params.receipt_id || params.checkout_id;
  const returnStatus = params.status || params.checkout_status;

  async function syncOrderState(attemptReturnConfirm: boolean) {
    if (attemptReturnConfirm && (params.provider === 'gateway' || params.provider === 'whop')) {
      const status = (returnStatus || 'succeeded') as 'succeeded' | 'failed' | 'canceled';
      if (status !== 'succeeded') {
        await paymentApi.confirmCheckoutReturn({
          orderId,
          paymentId: returnPaymentId,
          status,
        });
        setReturnError('Your checkout session was canceled or did not complete.');
        return null;
      }

      try {
        await paymentApi.confirmCheckoutReturn({
          orderId,
          paymentId: returnPaymentId,
          status: 'succeeded',
          sig: params.sig,
        });
      } catch (err: any) {
        if (params.sig) {
          throw err;
        }
      }
    }

    const res = await orderApi.getById(orderId);
    if (res.data.success) {
      const loaded = res.data.data;
      setOrder(loaded);
      if (loaded.paymentStatus === 'CAPTURED') {
        await refreshCart().catch(() => {});
        try {
          confetti({ particleCount: 90, spread: 70, origin: { y: 0.6 } });
        } catch {}
      }
      return loaded;
    }
    return null;
  }

  useEffect(() => {
    let cancelled = false;
    let pollTimer: number | undefined;

    async function confirmAndLoadOrder() {
      if (!orderId) {
        setIsLoading(false);
        return;
      }

      setIsLoading(true);
      setReturnError(null);

      try {
        const loaded = await syncOrderState(true);
        if (cancelled) return;
        setIsLoading(false);

        // If external gateway settlement webhook takes a moment after redirect, poll cleanly
        if (loaded && loaded.paymentStatus === 'PENDING') {
          let attempts = 0;
          const schedulePoll = () => {
            if (cancelled || attempts >= 8) return;
            attempts += 1;
            pollTimer = window.setTimeout(async () => {
              try {
                const updated = await syncOrderState(true);
                if (!cancelled && updated && updated.paymentStatus === 'PENDING') {
                  schedulePoll();
                }
              } catch {
                if (!cancelled) schedulePoll();
              }
            }, 2500);
          };
          schedulePoll();
        }
      } catch (err: any) {
        if (!cancelled) {
          console.error(err);
          setReturnError(err.response?.data?.message || 'Could not verify payment redirect.');
          setIsLoading(false);
        }
      }
    }

    confirmAndLoadOrder();
    return () => {
      cancelled = true;
      if (pollTimer) window.clearTimeout(pollTimer);
    };
  }, [orderId, params.provider, returnStatus, returnPaymentId, params.sig]);

  const handleManualReverify = async () => {
    setIsVerifyingPending(true);
    try {
      await syncOrderState(true);
    } catch {
      // keep current pending status visible
    } finally {
      setIsVerifyingPending(false);
    }
  };

  if (isLoading) {
    return (
      <div className="max-w-xl mx-auto px-4 py-20 text-center text-slate-500">
        <div className="inline-block animate-spin w-8 h-8 border-2 border-brand-600 border-t-transparent rounded-full mb-3" />
        <p className="text-sm font-medium">Retrieving verified order receipt...</p>
      </div>
    );
  }

  if (returnError || !order) {
    return (
      <div className="max-w-xl mx-auto px-4 py-20 text-center space-y-4">
        <div className="w-12 h-12 rounded-full bg-rose-50 text-rose-600 flex items-center justify-center mx-auto">
          <AlertCircle className="w-6 h-6" />
        </div>
        <h2 className="text-xl font-bold text-slate-900">
          {returnError ? 'Payment Redirect Not Completed' : 'Order Receipt Unavailable'}
        </h2>
        <p className="text-xs text-slate-500">
          {returnError || 'Could not load the requested order details.'}
        </p>
        <div className="flex justify-center gap-3 pt-2">
          <Button variant="secondary" onClick={() => onNavigate('shop')}>
            Browse Catalog
          </Button>
          <Button variant="primary" onClick={() => onNavigate('home')}>
            Return to Store
          </Button>
        </div>
      </div>
    );
  }

  const isCaptured = order.paymentStatus === 'CAPTURED';
  const isPendingPayment = order.paymentStatus === 'PENDING';
  const digitalItems = order.items.filter((i: any) => i.isDigital);
  const physicalItems = order.items.filter((i: any) => !i.isDigital);

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12 space-y-8">
      {/* Status Hero Card */}
      <div className="bg-white rounded-2xl border border-slate-200 p-8 sm:p-10 text-center space-y-4 shadow-subtle">
        <div
          className={`w-16 h-16 rounded-full flex items-center justify-center mx-auto ${
            isCaptured
              ? 'bg-emerald-50 text-emerald-600'
              : isPendingPayment
              ? 'bg-amber-50 text-amber-600'
              : 'bg-rose-50 text-rose-600'
          }`}
        >
          {isCaptured ? (
            <CheckCircle2 className="w-10 h-10 stroke-[2.2]" />
          ) : isPendingPayment ? (
            <RefreshCw className="w-8 h-8 animate-spin" />
          ) : (
            <AlertCircle className="w-9 h-9" />
          )}
        </div>

        <div>
          <span
            className={`text-xs font-bold px-3 py-1 rounded-full uppercase tracking-wider ${
              isCaptured
                ? 'text-emerald-700 bg-emerald-50'
                : isPendingPayment
                ? 'text-amber-800 bg-amber-50'
                : 'text-rose-700 bg-rose-50'
            }`}
          >
            {isCaptured
              ? 'Payment Captured & Verified'
              : isPendingPayment
              ? 'Confirming Payment Settlement...'
              : 'Payment Not Captured'}
          </span>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight mt-3">
            {isCaptured
              ? 'Thank you for your order!'
              : isPendingPayment
              ? 'Finalizing your digital vault access'
              : 'Order payment did not complete'}
          </h1>
          <p className="text-sm text-slate-500 mt-1 max-w-md mx-auto">
            {isCaptured ? (
              <>
                Order <strong className="text-slate-900 font-mono">{order.orderNumber}</strong> has been
                confirmed. A copy of the receipt has been emailed to {order.customerEmail}.
              </>
            ) : isPendingPayment ? (
              <>
                Order <strong className="text-slate-900 font-mono">{order.orderNumber}</strong> is waiting
                for hosted gateway payment confirmation before releasing your product packages.
              </>
            ) : (
              <>
                Order <strong className="text-slate-900 font-mono">{order.orderNumber}</strong> cannot unlock
                downloads until payment succeeds at hosted checkout.
              </>
            )}
          </p>
        </div>

        <div className="pt-2 flex flex-wrap justify-center gap-3">
          {isPendingPayment && (
            <Button
              variant="primary"
              size="sm"
              isLoading={isVerifyingPending}
              onClick={handleManualReverify}
              leftIcon={<RefreshCw className="w-4 h-4" />}
            >
              Verify Payment & Unlock
            </Button>
          )}
          {isCaptured && digitalItems.length > 0 && (
            <Button
              variant="primary"
              size="sm"
              onClick={() => onNavigate('account', { tab: 'downloads' })}
              leftIcon={<Download className="w-4 h-4" />}
            >
              Open Digital Vault
            </Button>
          )}
          <Button
            variant="secondary"
            size="sm"
            onClick={() => onNavigate('account', { tab: 'orders' })}
            leftIcon={<Package className="w-4 h-4" />}
          >
            Track in My Orders
          </Button>
          <Button
            variant="outline"
            size="sm"
            onClick={() => onNavigate('shop')}
            rightIcon={<ArrowRight className="w-4 h-4" />}
          >
            Continue Shopping
          </Button>
        </div>
      </div>

      {/* Digital Assets & License Keys Card (strictly unlocked after CAPTURED settlement) */}
      {isCaptured && digitalItems.length > 0 && (
        <div className="bg-gradient-to-br from-blue-50/70 to-indigo-50/70 rounded-2xl border border-blue-200 p-6 sm:p-8 space-y-6">
          <div className="flex items-start justify-between">
            <div>
              <span className="text-[10px] font-bold uppercase tracking-wider text-blue-700 bg-blue-100 px-2 py-0.5 rounded">
                INSTANT DIGITAL VAULT
              </span>
              <h2 className="text-lg font-bold text-slate-900 mt-1">Your Digital Products & Keys</h2>
              <p className="text-xs text-slate-600 mt-0.5">
                Download your full commercial archive and activate using your cryptographic license key.
              </p>
            </div>
            <ShieldCheck className="w-6 h-6 text-blue-600 shrink-0" />
          </div>

          <div className="space-y-4">
            {digitalItems.map((item: any) => {
              const license = item.digitalLicense;
              const itemDownload = order.downloadPermissions?.find(
                (perm: any) => perm.productFile?.productId === item.productId
              );
              return (
                <div
                  key={item.id}
                  className="bg-white rounded-xl border border-blue-100 p-5 space-y-4 shadow-subtle"
                >
                  <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                    <div>
                      <h3 className="text-sm font-bold text-slate-900">{item.title}</h3>
                      <p className="text-xs text-slate-500">
                        {itemDownload?.productFile?.title || 'Verified Digital Package'} • Version{' '}
                        {itemDownload?.productFile?.version || '1.0.0'}
                        {itemDownload?.productFile?.fileSize ? ` • ${itemDownload.productFile.fileSize}` : ''}
                      </p>
                    </div>

                    {/* Download button strictly matched to this item's productId */}
                    {itemDownload && (
                      <a
                        href={`/api/digital/download/${itemDownload.token}`}
                        download={itemDownload.productFile?.title || undefined}
                        className="inline-flex items-center gap-1.5 px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg text-xs font-semibold shadow-sm transition-colors"
                      >
                        <Download className="w-3.5 h-3.5" />
                        <span>Download Package</span>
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
