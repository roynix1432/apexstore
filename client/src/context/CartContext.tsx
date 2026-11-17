import React, { createContext, useContext, useState, useEffect, useCallback } from 'react';
import { CartTotals } from '../types';
import { cartApi } from '../services/api';
import { useToast } from './ToastContext';

interface CartContextValue {
  cart: CartTotals | null;
  totalItemsCount: number;
  isLoading: boolean;
  isDrawerOpen: boolean;
  setIsDrawerOpen: (open: boolean) => void;
  addToCart: (productId: string, variantId?: string | null, quantity?: number) => Promise<boolean>;
  updateQuantity: (itemId: string, quantity: number) => Promise<void>;
  removeItem: (itemId: string) => Promise<void>;
  applyCoupon: (code: string) => Promise<boolean>;
  removeCoupon: () => Promise<void>;
  refreshCart: () => Promise<void>;
}

const CartContext = createContext<CartContextValue | undefined>(undefined);

export const CartProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [cart, setCart] = useState<CartTotals | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [isDrawerOpen, setIsDrawerOpen] = useState(false);
  const { showToast } = useToast();

  const refreshCart = useCallback(async () => {
    try {
      const res = await cartApi.getCart();
      if (res.data.success) {
        setCart(res.data.data.cart);
      }
    } catch (err) {
      console.error('Failed to fetch cart:', err);
    }
  }, []);

  useEffect(() => {
    refreshCart();
  }, [refreshCart]);

  const totalItemsCount = cart?.items.reduce((sum, item) => sum + item.quantity, 0) || 0;

  const addToCart = async (productId: string, variantId?: string | null, quantity = 1): Promise<boolean> => {
    setIsLoading(true);
    try {
      const res = await cartApi.addToCart({ productId, variantId, quantity });
      if (res.data.success) {
        setCart(res.data.data.cart);
        showToast('Item added to shopping bag');
        setIsDrawerOpen(true);
        return true;
      }
      return false;
    } catch (err: any) {
      showToast(err.response?.data?.message || 'Failed to add item to bag', 'error');
      return false;
    } finally {
      setIsLoading(false);
    }
  };

  const updateQuantity = async (itemId: string, quantity: number) => {
    try {
      const res = await cartApi.updateQuantity(itemId, quantity);
      if (res.data.success) {
        setCart(res.data.data.cart);
      }
    } catch (err: any) {
      showToast(err.response?.data?.message || 'Failed to update quantity', 'error');
    }
  };

  const removeItem = async (itemId: string) => {
    try {
      const res = await cartApi.removeItem(itemId);
      if (res.data.success) {
        setCart(res.data.data.cart);
        showToast('Item removed from bag');
      }
    } catch (err: any) {
      showToast(err.response?.data?.message || 'Failed to remove item', 'error');
    }
  };

  const applyCoupon = async (code: string): Promise<boolean> => {
    try {
      const res = await cartApi.applyCoupon(code);
      if (res.data.success) {
        setCart(res.data.data.cart);
        showToast(`Coupon ${code.toUpperCase()} applied!`);
        return true;
      }
      return false;
    } catch (err: any) {
      showToast(err.response?.data?.message || 'Invalid coupon code', 'error');
      return false;
    }
  };

  const removeCoupon = async () => {
    try {
      const res = await cartApi.removeCoupon();
      if (res.data.success) {
        setCart(res.data.data.cart);
        showToast('Coupon removed');
      }
    } catch (err: any) {
      showToast(err.response?.data?.message || 'Failed to remove coupon', 'error');
    }
  };

  return (
    <CartContext.Provider
      value={{
        cart,
        totalItemsCount,
        isLoading,
        isDrawerOpen,
        setIsDrawerOpen,
        addToCart,
        updateQuantity,
        removeItem,
        applyCoupon,
        removeCoupon,
        refreshCart,
      }}
    >
      {children}
    </CartContext.Provider>
  );
};

export const useCart = () => {
  const context = useContext(CartContext);
  if (!context) throw new Error('useCart must be used within CartProvider');
  return context;
};
