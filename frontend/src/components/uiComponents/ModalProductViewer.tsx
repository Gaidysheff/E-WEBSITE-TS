import { XIcon, ZoomInIcon } from "lucide-react";
import { useEffect, useState } from "react";

import ImageMagnifier from "@/components/imageMagnifier/ImageMagnifier";

type Props = {
  src: string;
  alt: string;
  zoomLevel?: number; // Кратность увеличения (например, 2.5x)
};

const ModalProductViewer = ({ src, alt, zoomLevel = 2.5 }: Props) => {
  const [isOpen, setIsOpen] = useState(false);

  // Закрытие по нажатию на клавишу Escape
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") setIsOpen(false);
    };
    if (isOpen) {
      window.addEventListener("keydown", handleKeyDown);
    }
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [isOpen]);

  return (
    <>
      {/* 1. Компактная картинка в карточке товара (ничего не ломает в верстке) */}
      <div
        onClick={() => setIsOpen(true)}
        className="group relative overflow-hidden rounded-lg cursor-zoom-in
        bg-card"
      >
        {/* <img
          src={src}
          alt={alt}
          className="w-full h-auto object-cover transition-transform
          duration-300 group-hover:scale-105"
        /> */}
        <ImageMagnifier
          src={src}
          alt={alt}
          zoomLevel={zoomLevel}
          // className="w-full h-[80vh]"
        />
        {/* Подсказка с иконкой лупы при наведении */}
        <div
          className="absolute bottom-3 right-3 bg-black/60 text-white p-2
          rounded-full opacity-0 group-hover:opacity-100 transition-opacity"
        >
          <ZoomInIcon className="size-5" />
        </div>
      </div>

      {/* 2. Полноэкранное модальное окно с лупой */}
      {isOpen && (
        <div
          onClick={() => setIsOpen(false)}
          className="fixed inset-0 z-50 flex items-center justify-center
          bg-black/80 backdrop-blur-sm p-4 md:p-10"
        >
          {/* Кнопка закрытия */}
          <button
            onClick={() => setIsOpen(false)}
            className="absolute top-5 right-5 z-50 p-2 bg-white/10 
            hover:bg-white/25 text-white rounded-full transition-colors
            cursor-pointer"
          >
            <XIcon className="size-6" />
          </button>

          {/* Контейнер с лупой (stopPropagation, чтобы клик по фото не закрывал окно) */}
          <div
            onClick={(e) => e.stopPropagation()}
            className="relative max-w-4xl max-h-[90vh] w-full flexitems-center
            justify-center bg-white rounded-xl overflow-hidden shadow-2xl"
          >
            <ImageMagnifier
              src={src}
              alt={alt}
              zoomLevel={zoomLevel}
              className="w-full h-[80vh]"
            />
          </div>
        </div>
      )}
    </>
  );
};

export default ModalProductViewer;
