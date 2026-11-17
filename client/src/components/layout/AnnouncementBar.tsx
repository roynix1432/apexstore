import React from 'react';
import { Sparkles, ArrowRight } from 'lucide-react';

interface AnnouncementBarProps {
  message?: string;
  onActionClick?: () => void;
}

export const AnnouncementBar: React.FC<AnnouncementBarProps> = ({
  message = '⚡ Summer Tech & Design Gala: Up to 40% OFF with code APEX40 | Free Express Shipping over ₹999',
  onActionClick,
}) => {
  return (
    <div className="bg-slate-900 text-white text-xs py-2 px-4 transition-colors select-none">
      <div className="max-w-7xl mx-auto flex items-center justify-center gap-2 text-center font-medium">
        <Sparkles className="w-3.5 h-3.5 text-amber-400 shrink-0 hidden sm:inline" />
        <span className="truncate">{message}</span>
        {onActionClick && (
          <button
            onClick={onActionClick}
            className="hidden md:inline-flex items-center gap-1 text-slate-300 hover:text-white underline font-semibold ml-2 text-xs"
          >
            <span>Shop Deals</span>
            <ArrowRight className="w-3 h-3" />
          </button>
        )}
      </div>
    </div>
  );
};
