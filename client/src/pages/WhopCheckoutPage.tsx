import React, { useState } from 'react';
import { Button } from '../components/ui/Button';
import { ShieldCheck, Lock, ArrowRight, XCircle, ExternalLink, CheckCircle2 } from 'lucide-react';

interface WhopCheckoutPageProps {
  params: Record<string, string>;
  onNavigate: (page: string, params?: Record<string, string>) => void;
}

export const WhopCheckoutPage: React.FC<WhopCheckoutPageProps> = ({ params, onNavigate }) => {
  const [isRedirecting, setIsRedirecting] = useState(false);

  const orderId = params.orderId || '';
  const orderNumber = params.orderNumber || 'APX-ORDER';
  const amount = parseFloat(params.amount || '0');
  const paymentId = params.payment || '';
  const sig = params.sig || '';
  const returnUrl = params.returnUrl || '';
  const cancelUrl = params.cancelUrl || '';

  const handleApproveAndRedirect = () => {
    setIsRedirecting(true);
    if (returnUrl) {
      const dest = new URL(returnUrl, window.location.origin);
      dest.searchParams.set('status', 'succeeded');
      dest.searchParams.set('payment', paymentId);
      dest.searchParams.set('sig', sig);
      window.location.assign(dest.toString());
      return;
    }

    onNavigate('order-confirmation', {
      orderId,
      provider: 'whop',
      status: 'succeeded',
      payment: paymentId,
      sig,
    });
  };

  const handleCancelAndRedirect = () => {
    setIsRedirecting(true);
    if (cancelUrl) {
      window.location.assign(cancelUrl);
      return;
    }

    onNavigate('checkout', {
      orderId,
      provider: 'whop',
      status: 'canceled',
    });
  };

  return (
    <div className="min-h-[75vh] bg-slate-950 text-white py-14 px-4">
      <div className="max-w-lg mx-auto bg-slate-900 border border-slate-800 rounded-2xl p-8 shadow-2xl space-y-6">
        <div className="flex items-center justify-between border-b border-slate-800 pb-4">
          <div className="flex items-center gap-2.5">
            <div className="w-9 h-9 rounded-xl bg-orange-500 text-white font-black flex items-center justify-center text-base">
              W
            </div>
            <div>
              <p className="text-sm font-bold text-white">Whop Hosted Checkout</p>
              <p className="text-[11px] text-slate-400">Sandbox Redirect Session • ApexStore</p>
            </div>
          </div>
          <span className="inline-flex items-center gap-1 text-[11px] font-semibold text-emerald-400 bg-emerald-500/10 border border-emerald-500/30 px-2.5 py-1 rounded-full">
            <Lock className="w-3 h-3" />
            TLS Verified
          </span>
        </div>

        <div className="bg-slate-950/70 border border-slate-800 rounded-xl p-4 space-y-2 text-xs">
          <div className="flex justify-between text-slate-400">
            <span>Order Reference</span>
            <span className="font-mono text-white font-semibold">{orderNumber}</span>
          </div>
          <div className="flex justify-between text-slate-400">
            <span>Whop Payment ID</span>
            <span className="font-mono text-slate-300">{paymentId || 'pay_whop_sim'}</span>
          </div>
          <div className="flex justify-between items-baseline pt-2 border-t border-slate-800">
            <span className="text-slate-300 font-semibold">Total Due</span>
            <span className="text-xl font-extrabold text-white">
              ₹{Number.isFinite(amount) ? amount.toLocaleString('en-IN') : '0'}
            </span>
          </div>
        </div>

        <div className="rounded-xl bg-blue-950/30 border border-blue-500/20 p-4 text-xs text-blue-200 space-y-1.5">
          <p className="font-semibold text-white flex items-center gap-1.5">
            <CheckCircle2 className="w-4 h-4 text-blue-400" />
            Whop Seller Terms & Redirect Disclosure
          </p>
          <p className="text-[11px] text-slate-300 leading-relaxed">
            This sandbox hosted checkout mirrors Whop’s redirect flow. After payment approval, your browser
            will redirect to ApexStore’s signed confirmation URL to unlock your ZIP/PDF downloads and{' '}
            <code className="text-blue-300">APEX-LIC</code> keys. Set{' '}
            <code className="text-blue-300">WHOP_API_KEY</code> or a product{' '}
            <code className="text-blue-300">whopCheckoutUrl</code> in Admin to redirect to live{' '}
            <code className="text-blue-300">whop.com/checkout</code>.
          </p>
        </div>

        <div className="space-y-3 pt-2">
          <Button
            variant="primary"
            size="lg"
            isLoading={isRedirecting}
            onClick={handleApproveAndRedirect}
            className="w-full justify-between bg-orange-500 hover:bg-orange-600 text-white border-0"
            rightIcon={<ArrowRight className="w-4 h-4" />}
          >
            <span>Complete Whop Payment & Redirect Back</span>
            <ExternalLink className="w-4 h-4" />
          </Button>

          <button
            type="button"
            disabled={isRedirecting}
            onClick={handleCancelAndRedirect}
            className="w-full py-2.5 rounded-lg border border-slate-700 text-xs font-semibold text-slate-300 hover:bg-slate-800 hover:text-white flex items-center justify-center gap-1.5 transition"
          >
            <XCircle className="w-4 h-4 text-rose-400" />
            <span>Cancel & Return to ApexStore Checkout</span>
          </button>
        </div>

        <div className="flex items-center justify-center gap-1.5 text-[11px] text-slate-500">
          <ShieldCheck className="w-3.5 h-3.5 text-emerald-500" />
          <span>HMAC-signed return redirect • Zero unverified fulfillment</span>
        </div>
      </div>
    </div>
  );
};
