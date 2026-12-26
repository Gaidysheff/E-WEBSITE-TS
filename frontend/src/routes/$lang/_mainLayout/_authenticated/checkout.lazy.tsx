import { paymentActionCP } from "@/api/actions.ts";
import { BASE_URL } from "@/api/api.ts";
import {
  bankCardSchema,
  type BankCardSchemaType,
} from "@/components/bankCard/bankCardSchema.ts";
import BankCardWithAnimation from "@/components/bankCard/BankCardWithAnimation.tsx";
import CheckoutSection from "@/components/checkout/CheckoutSection.tsx";
// import DeliveryOptions, {
//   options,
// } from "@/components/checkout/DeliveryOptions.tsx";
import { getDeliveryOptionsAction } from "@/api/actions.ts";
import { AppLink as Link } from "@/components/appLink/AppLink";
import DeliveryOptions from "@/components/checkout/DeliveryOptions.tsx";
import MiniCartItem from "@/components/checkout/MiniCartItem.tsx";
import PaymentMethodToggle from "@/components/checkout/PaymentMethodToggle.tsx";
import PaymentLoader from "@/components/loader/PaymentLoader.tsx";
import YandexMap from "@/components/map/YandexMap.tsx";
import AddressFormTanstack from "@/components/order/AddressFormTanstack.tsx";
import ShippingInfo from "@/components/profile/ShippingInfo.tsx";
import Modal from "@/components/uiComponents/Modal.tsx";
import { useAppNavigate } from "@/hooks/useAppNavigate.ts";
import { useI18nContext } from "@/i18n/i18n-react";
import {
  type CPResponse,
  type DeliveryOption,
  type PaymentMethod,
} from "@/lib/types.ts";
import { CURRENT_YEAR } from "@/lib/utilities.ts";
import { useCart } from "@/store/CartContext.tsx";
import { useUser } from "@/store/UserContext.tsx";
import { useForm } from "@tanstack/react-form";
import { createLazyFileRoute } from "@tanstack/react-router";
import { CreditCard, MapPin, PackageSearch, Truck, Zap } from "lucide-react";
import { useEffect, useRef, useState } from "react";

// import { NumericFormat } from "react-number-format";
import { useCurrency } from "@/store/CurrencyContext";

import { toast } from "react-toastify";

export const Route = createLazyFileRoute(
  "/$lang/_mainLayout/_authenticated/checkout",
)({
  component: CheckoutPage,
});

function CheckoutPage() {
  const { LL } = useI18nContext();

  const [isAddressModalOpen, setIsAddressModalOpen] = useState<boolean>(false);
  const [is3DSModalOpen, setIs3DSModalOpen] = useState<boolean>(false);

  const [paymentMethod, setPaymentMethod] = useState<PaymentMethod>("card");

  const { items, totalPrice, cartCode, clearCartAfterOrder } = useCart();
  const { user, isLoading } = useUser();

  const address = user?.address;

  const navigate = useAppNavigate();

  const { currency, formatPrice } = useCurrency();

  // Рассчитываем и форматируем справочную цену для иностранца
  const displayedPrice = formatPrice(totalPrice);

  // Всегда выводим строгую сумму в рублях для платежного шлюза
  const rubPriceString = `${Math.round(totalPrice).toLocaleString()} ₽`;

  // ====================== DeliveryOptions ===========================

  const [options, setOptions] = useState<DeliveryOption[]>([]);
  const [delivery, setDelivery] = useState<DeliveryOption | null>(null);
  const [loadingOptions, setLoadingOptions] = useState(true);

  // 1. Загружаем опции один раз при монтировании чекаута
  useEffect(() => {
    const fetchOptions = async () => {
      // --------------- Fetching delay ----------------------
      // await new Promise((resolve) => setTimeout(resolve, 5000));
      // -----------------------------------------------------
      try {
        const response = await getDeliveryOptionsAction();
        setOptions(response.data);

        // Сразу устанавливаем самовывоз по умолчанию
        const pickup = response.data.find(
          (opt: DeliveryOption) => opt.is_pickup,
        );
        setDelivery(pickup || response.data[0]);
      } finally {
        setLoadingOptions(false);
      }
    };
    fetchOptions();
  }, []);

  // Остальная логика расчета цены
  const finalTotal = totalPrice + Number(delivery?.price || 0);

  // ======================================================================

  // ----------------- TanStack Form -----------------------
  // Создаем форму ЗДЕСЬ, чтобы иметь к ней полный доступ

  const bankCardForm = useForm({
    defaultValues: {
      cardNumber: "",
      userName: "",
      cvc: "",
      month: "01",
      year: String(CURRENT_YEAR),
    } as BankCardSchemaType,

    validators: {
      onChange: bankCardSchema,
      // onChangeAsync: bankCardSchema,
      // onChangeAsyncDebounceMs: 500,

      // Валидируем при загрузке (чтобы кнопка знала статус сразу)
      onMount: bankCardSchema, // ПРИНУДИТЕЛЬНАЯ ПРОВЕРКА ПРИ ЗАГРУЗКЕ
    },

    onSubmit: async ({ value }) => {
      // 1. TanStack Form сам поставит isSubmitting в true
      // Кнопка переключится в "Processing...", пока этот await не завершится
      try {
        await CardDataHandler(value); // Обязательно await, иначе isSubmitting сразу станет false
      } catch (err) {
        // Выводим toast пользователю, чтобы он видел ошибку шлюза
        toast.error(
          typeof err === "string" ? err : LL.checkout.toast.onSubmit.error(),
          // "Payment Error. Check card details.",
        );

        console.error("Caught in onSubmit:", err);
        // Ошибка здесь вернет кнопку в обычное состояние
      }
      // 2. После завершения async функции isSubmitting вернется в false
    },
  });

  // ------------------ Валидация --------------------------

  // 1. Проверка адреса (если не самовывоз)
  const isAddressReady =
    delivery?.is_pickup === true || !!user?.address?.street;

  // -------- Сценарий Реализации 3D Secure (Эмуляция) ---------

  const [threeDSData, setThreeDSData] = useState<{
    acsUrl: string;
    paReq: string;
    transactionId: string;
  } | null>(null);

  const handle3DSecure = (
    acsUrl: string,
    paReq: string,
    transactionId: string,
  ) => {
    // 1. Создаем форму для отправки в банк
    const form = document.createElement("form");
    form.method = "POST";
    form.action = acsUrl;
    form.target = "three-d-secure-frame"; // Имя iframe в модалке

    // 2. Добавляем скрытые поля
    const inputs = {
      PaReq: paReq,
      MD: transactionId,
      TermUrl: "https://your-site.com",
    };
    Object.entries(inputs).forEach(([name, value]) => {
      const input = document.createElement("input");
      input.type = "hidden";
      input.name = name;
      input.value = value;
      form.appendChild(input);
    });

    document.body.appendChild(form);
    setIs3DSModalOpen(true); // модалка с формой в iframe
    form.submit();
    document.body.removeChild(form);
    setThreeDSData({ acsUrl, paReq, transactionId });
  };

  // const CardDataHandler = (CardData: Record<string, string>) => {
  const CardDataHandler = async (CardData: Record<string, string>) => {
    // return new Promise((resolve, reject) => {

    if (isLoading) return; // Ждем загрузки профиля

    const userEmail = user?.email || "guest@example.com";
    const userPhone = user?.phone;
    // const userPhone = user?.address?.phone;
    const fullName = `${user?.firstName} ${user?.lastName}`;
    const orderAddress = `${user?.address?.street}, ${user?.address?.city}, ${user?.address?.state}`;

    // 1. Собираем данные для чека (Customer & Items)
    // Эти данные обычно приходят из контекста корзины или профиля
    const customerReceipt = {
      Items: items.map((item) => ({
        label: item.product.name, // Наименование товара
        price: item.product.price, // Цена за единицу
        quantity: item.quantity, // Количество
        amount: item.product.price * item.quantity, // Сумма по позиции
        vat: 22, // Ставка НДС (если есть)
        method: 0, // Признак способа расчета (полная оплата)
        object: 0, // Признак предмета расчета (товар)
      })),
      email: userEmail, // Обязательно для электронного чека
      phone: userPhone, // Обязательно, если нет email
      totalAmount: finalTotal,
      shippingMethod: delivery?.id,
      paymentMethod: paymentMethod,
      // Если это самовывоз, адрес берем из константы магазина
      shippingAddress:
        delivery?.is_pickup === true
          ? "Self-pickup: Pechatnikov 1"
          : orderAddress,
      taxationSystem: 0, // Система налогообложения магазина
    };

    // ================ Эмуляция =====================

    if (CardData.userName === "FAIL TEST") {
      // new Promise((res) => setTimeout(res, 2000));
      toast.error(LL.checkout.toast.fail.error());
      // toast.error("Имитация ошибки: Карта отклонена");
      // return reject("Declined");
      throw new Error("Declined");
    }

    // ================== Код от CloudPayments =============================
    // Проверка наличия объекта window.cp перед созданием экземпляра Checkout
    const cpGlobal = (window as any).cp;

    if (!cpGlobal || !cpGlobal.Checkout) {
      toast.error(LL.checkout.toast.preSubmit.error());
      // toast.error(
      //   "Платежный модуль не загрузился. Отключите блокировщик рекламы и обновите страницу.",
      // );
      return;
    }

    const checkout = new cp.Checkout({
      publicId: "test_api_000000000000000001",
    });

    const fieldValues = {
      cvv: CardData.cvc,
      cardNumber: CardData.cardNumber,
      expDateMonth: CardData.month,
      expDateYear: CardData.year.slice(-2), // Превратит "2026" в "26"
    };

    try {
      // Ждем создания криптограммы (если библиотека CP поддерживает Promise,
      // если нет — оставляем callback, но выносим вызов API наружу)
      const cryptogram = await new Promise<string>((res, rej) => {
        checkout
          .createPaymentCryptogram(fieldValues)
          .then((crypto) => res(crypto))
          .catch((err) => rej(err));
      });

      console.log("Криптограмма успешно создана:", cryptogram);
      // checkout
      //   .createPaymentCryptogram(fieldValues)
      //   .then(async (cryptogram: string) => {
      //     // Криптограмма готова!
      //     console.log("Криптограмма успешно создана:", cryptogram);

      // 2. Формируем финальный объект для нашего Бэкенда
      const paymentData = {
        cart_code: cartCode,
        amount: finalTotal, // Из useCart + Delivery
        currency: "RUB",
        name: CardData.userName, // Для банковского эквайринга (латиница)
        cryptogram: cryptogram, // Используем НАСТОЯЩУЮ криптограмму
        invoiceId: `INV-${Date.now()}`, // Генерация ID заказа
        description: `Оплата заказа в магазине`,
        // Добавляем данные для фискализации
        jsonData: JSON.stringify({
          customerReceipt, // Облачная касса возьмет данные отсюда
          userContact: fullName, // Настоящее имя из профиля
          address: orderAddress, // Адрес доставки
        }),
      };

      // Прямой линейный вызов без лишних вложенностей
      const result = (await paymentActionCP(paymentData)) as CPResponse;

      if (result.Success) {
        toast.success(LL.checkout.toast.result.success());
        // toast.success("Payment successful!");

        // clearCartAfterOrder(); // Очищаем стейт

        await navigate({
          to: "/$lang/success",
          search: { orderId: result.TransactionId, cryptogram },
        });

        return result;
      } else {
        toast.error(`${LL.checkout.toast.result.error()} ${result.Message}`);
        // toast.error(`Payment declined: ${result.Message}`);
        throw new Error(result.Message);
      }

      // try {
      //   const result = (await paymentActionCP(paymentData)) as CPResponse;

      //   if (result.Success) {
      //     toast.success("Payment successful!");

      //     clearCartAfterOrder(); // Метод из useCart()

      //     navigate({
      //       to: "/$lang/success", // Улетаем на страницу успеха
      //       search: { orderId: result.TransactionId }, // Передаем ID
      //       // search: { orderId: result.TransactionId, cryptogram }, // Передаем ID
      //     });
      //     resolve(result); // Успех: перенаправляем на страницу "Спасибо"
      //   } else if (result.Message === "Need3dSecure") {
      //     // Имитация 3D Secure (если транзакция требует подтверждения SMS)
      //     handle3DSecure(result.AcsUrl, result.PaReq, result.TransactionId);
      //   } else {
      //     // ВМЕСТО navigate({ to: "/failed" })
      //     // Просто показываем ошибку и позволяем юзеру попробовать снова
      //     toast.error(`Payment declined: ${result.Message}`, {
      //       position: "top-center",
      //       autoClose: 5000,
      //     });
      //     reject(result.Message); // Ошибка: например, "Недостаточно средств"
      //   }
    } catch (apiError: any) {
      // Направляем на страницу неудачи
      navigate({ to: "/$lang/failed" });

      console.error("=== ПОДРОБНОСТИ ОШИБКИ АПИ ===", apiError);

      // Если это понятная ошибка валидации от CloudPayments
      // (как {cardNumber: 'CardNumber_Invalid'})
      if (apiError?.cardNumber === "CardNumber_Invalid" || apiError?.message) {
        toast.error(LL.checkout.toast.server.errorOne());
        // toast.error("Payment Error. Check card details.");
      } else {
        // Если это реально упал сервер или пропал интернет
        toast.error(LL.checkout.toast.server.errorTwo());
        // toast.error("Connection error. Please try again.");
      }

      throw apiError;
    }
  };

  // .catch((errors) => {
  //   console.log("🚀 ~ CheckoutPage ~ errors:", errors);
  //   reject("Ошибка валидации карты на стороне шлюза");
  // });

  useEffect(() => {
    if (paymentMethod !== "card") {
      // Очищаем форму, если выбрали не карту
      bankCardForm.reset();
    }
  }, [paymentMethod]);

  const formRef = useRef<HTMLFormElement>(null);

  useEffect(() => {
    if (is3DSModalOpen && threeDSData && formRef.current) {
      // Небольшая задержка, чтобы iframe успел инициализироваться в DOM
      const timer = setTimeout(() => {
        formRef.current?.submit();
      }, 300);
      return () => clearTimeout(timer);
    }
  }, [is3DSModalOpen, threeDSData]);

  useEffect(() => {
    const handleMessage = (event: MessageEvent) => {
      if (event.data === "3ds-success") {
        setIs3DSModalOpen(false);
        clearCartAfterOrder(); // Очищаем корзину
        navigate({ to: "/$lang/success" });
      }
      if (event.data === "3ds-fail") {
        setIs3DSModalOpen(false);
        toast.error(LL.checkout.toast.server.errorThree());
        // toast.error("3D Secure verification failed");
      }
    };

    window.addEventListener("message", handleMessage);
    return () => window.removeEventListener("message", handleMessage);
  }, []);

  return (
    <div className="container">
      <div
        className="grid lg:grid-cols-12 gap-8 sm:py-10 xsm:mb-2 sm:mb-8
        scale-[0.85] 2xsm:scale-[0.9] xsm:scale-[0.95] sm:scale-100"
      >
        {/* ЛЕВАЯ ЧАСТЬ (8 колонок) */}
        <div
          className="lg:col-span-8 space-y-6 max-2xsm:-mt-40 max-xsm:-mt-20
            max-sm:-mt-8"
        >
          {/* ----------------- 1. Получатель и Адрес ----------------- */}
          <CheckoutSection
            title={`1. ${LL.checkout.address()}`}
            // title="1. Shipping Address"
            icon={<MapPin />}
            isCompleted={!!user?.address?.street}
          >
            <ShippingInfo user={user} isLoading={isLoading} forCheckoutPage />
            <Modal
              addressForm
              address={address}
              isModalOpen={isAddressModalOpen}
              setIsModalOpen={setIsAddressModalOpen}
            >
              <AddressFormTanstack
                address={address}
                setIsModalOpen={setIsAddressModalOpen}
              />
            </Modal>
          </CheckoutSection>
          {/* ---------------------- 2. Доставка ---------------------- */}

          <CheckoutSection
            title={`2. ${LL.checkout.delivery()}`}
            // title="2. Delivery Method"
            icon={<Truck />}
            isCompleted
          >
            <DeliveryOptions
              options={options} // Передаем уже загруженные данные
              selectedId={delivery?.id}
              onSelect={setDelivery}
              loading={loadingOptions} // Передаем состояние загрузки
            />
            {delivery?.is_pickup === true && (
              <div className="mt-6">
                <YandexMap />
              </div>
            )}
          </CheckoutSection>

          {/* ----------------------- 3. Оплата ----------------------- */}
          <bankCardForm.Subscribe
            selector={(state) => state.canSubmit}
            children={(canSubmit) => (
              <CheckoutSection
                title={`3. ${LL.checkout.payment()}`}
                // title="3. Payment Method"
                icon={<CreditCard />}
                isCompleted={paymentMethod === "card" ? canSubmit : true}
                // Теперь маркер "Done" будет загораться мгновенно
              >
                <PaymentMethodToggle
                  selected={paymentMethod}
                  onSelect={setPaymentMethod}
                />

                {paymentMethod === "card" && (
                  <div className="mt-6">
                    <BankCardWithAnimation
                      // onSubmitData={CardDataHandler}
                      bankCardForm={bankCardForm}
                    />
                  </div>
                )}
                {paymentMethod === "sbp" && (
                  <div
                    className="mt-6 p-6 bg-gray-50 rounded-xl text-center
                      border-2 border-dashed"
                  >
                    <Zap className="mx-auto mb-2 text-myMainColor" />
                    <p className="text-sm text-gray-600">
                      QR-code will be generated after clicking "Pay"
                    </p>
                  </div>
                )}
              </CheckoutSection>
            )}
          />

          {/* ---------- 4. Обзор товаров (Компактный список) ---------- */}
          <CheckoutSection
            title={`4. ${LL.checkout.items()}`}
            // title="4. Review Items"
            icon={<PackageSearch />}
          >
            <div className="space-y-1">
              {items.map((item) => (
                <MiniCartItem key={item.id} cartItem={item} />
              ))}
            </div>

            {/* Ссылка "Вернуться к редактированию" на случай, если юзер передумал */}
            <Link
              // from="/"
              to={`/$lang/cart/${cartCode}`}
              className="text-xs text-primaryDark/50 hover:underline mt-4
                inline-block"
            >
              {LL.checkout.edit()}
              {/* Edit order in cart */}
            </Link>
          </CheckoutSection>
        </div>

        {/* ПРАВАЯ ЧАСТЬ (4 колонки) — СТИКИ-БЛОК */}
        <div className="lg:col-span-4">
          <div
            className="sticky top-24 p-6 rounded-2xl border
              border-gray-100"
          >
            <h2 className="text-xl font-bold mb-6">
              {LL.checkout.summary()}
              {/* Order Summary */}
            </h2>
            <div className="space-y-3 text-sm">
              <div className="flex justify-between">
                <span>
                  {LL.checkout.itemsTotal()}
                  {/* Items total */}
                </span>
                <span>
                  {formatPrice(totalPrice)}

                  {/* <NumericFormat
                    value={totalPrice}
                    displayType={"text"}
                    decimalScale={2}
                    fixedDecimalScale
                    thousandSeparator=" "
                    decimalSeparator="."
                    // prefix={"$ "}
                    suffix={" ₽"}
                  /> */}
                </span>
              </div>
              <div className="flex justify-between">
                <span>
                  {LL.checkout.shipping()}
                  {/* Shipping */}
                </span>
                <span>
                  {formatPrice(delivery?.price ?? 0)}

                  {/* <NumericFormat
                    value={delivery?.price}
                    displayType={"text"}
                    decimalScale={2}
                    fixedDecimalScale
                    thousandSeparator=" "
                    decimalSeparator="."
                    // prefix={"$ "}
                    suffix={" ₽"}
                  /> */}
                </span>
              </div>
              <div className="border-t pt-3 mt-3 flex justify-between font-bold text-lg">
                <span>
                  {LL.checkout.total()}
                  {/* Total */}
                </span>
                <span className="text-myMainColor">
                  {formatPrice(finalTotal)}
                  {currency === "RUB" ? "" : "*"}
                  {/* <NumericFormat
                  value={finalTotal}
                  displayType={"text"}
                  decimalScale={2}
                  fixedDecimalScale
                  thousandSeparator=" "
                  decimalSeparator="."
                  // prefix={"$ "}
                  suffix={" ₽"}
                   /> */}
                </span>
              </div>
            </div>
            {/* ---------------------------------------------------------- */}
            <bankCardForm.Subscribe
              selector={(state) => [state.canSubmit, state.isSubmitting]}
            >
              {([canSubmit, isSubmitting]) => {
                // Вычисляем готовность внутри подписки
                const isPaymentReady =
                  paymentMethod === "card" ? canSubmit : true;
                const canPay = isAddressReady && isPaymentReady && !isLoading;

                return (
                  <div>
                    <button
                      type="button"
                      disabled={!canPay || isSubmitting}
                      onClick={() => bankCardForm.handleSubmit()}
                      className="w-full mt-8 bg-primaryDarker text-primaryLighter
                        h-auto p-3 rounded-xl transition-transform cursor-pointer
                        text-sm xsm:text-base sm:text-lg lg:text-base xl:text-lg
                        border-2 border-primaryDark transition-all duration-300
                        active:hover:bg-primary hover:scale-105
                        disabled:hover:scale-100 disabled:opacity-50
                        disabled:cursor-not-allowed disabled:text-primary
                        drop-shadow-[5px_5px_5px_rgba(0,0,0,0.5)]
                        dark:shadow-[5px_5px_5px_rgba(255,255,255,0.5)]"
                    >
                      {isSubmitting ? (
                        // <Loader className="animate-spin mx-auto" />
                        <PaymentLoader />
                      ) : (
                        <>
                          <span className="lg:hidden">
                            {LL.checkout.pay()} {/* Place Order & Pay  */}
                          </span>
                          <span className="max-lg:hidden">
                            {LL.checkout.payShort()}{" "}
                            {/* Place Order <br /> & <br /> Pay{" "} */}
                          </span>

                          {rubPriceString}
                          {/* {formatPrice(finalTotal)} */}

                          {/* <NumericFormat
                            value={finalTotal}
                            displayType={"text"}
                            decimalScale={2}
                            fixedDecimalScale
                            thousandSeparator=" "
                            decimalSeparator="."
                            // prefix={"$ "}
                            suffix={" ₽"}
                            className="font-bold"
                          /> */}
                        </>
                      )}
                    </button>
                    <div>
                      {/* Если выбраны USD или EUR, пишем под кнопкой вежливую подсказку-объяснение */}
                      {currency !== "RUB" && (
                        <p className="text-xs text-center text-muted-foreground italic p-2">
                          {LL.checkout.footnote()}
                          {displayedPrice}
                          {/* {locale === "ru"
? `* Оплата производится в рублях. Примерная сумма по курсу сайта: ~ ${displayedPrice}`
: `* Payments are processed in RUB. Approximate amount in your currency: ~ ${displayedPrice}`} */}
                        </p>
                      )}
                    </div>
                  </div>
                );
              }}
            </bankCardForm.Subscribe>

            {/* ---------------------------------------------------------- */}

            {delivery?.is_pickup === true &&
              paymentMethod === "card" &&
              !user?.address?.street && (
                <div
                  className="mt-10 p-4 bg-blue-50 rounded-lg text-xs
                  text-blue-700"
                >
                  ℹ️ Для оплаты картой при самовывозе укажите ваши данные как
                  плательщика.
                </div>
              )}
          </div>
        </div>
        {/* {bankCardForm.state.isSubmitting && <PaymentLoader />} */}

        <Modal
          isModalOpen={is3DSModalOpen}
          setIsModalOpen={setIs3DSModalOpen}
          iframe
        >
          <form
            method="POST"
            target="3ds-frame"
            ref={formRef}
            action={threeDSData?.acsUrl}
          >
            <input type="hidden" name="PaReq" value={threeDSData?.paReq} />
            <input
              type="hidden"
              name="TransactionId"
              value={threeDSData?.transactionId}
            />
            <input
              type="hidden"
              name="TermUrl"
              value={`${BASE_URL}/api/core_app/payments/post3ds/`}
            />
          </form>
        </Modal>
      </div>
    </div>
  );
}
