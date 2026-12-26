import { type MouseEvent, useState } from "react";

type Props = {
  src: string;
  alt: string;
  zoomLevel?: number; // Кратность увеличения (например, 2.5x)
  className?: string;
};

const ImageMagnifier = ({
  src,
  alt,
  zoomLevel = 2.5,
  className = "",
}: Props) => {
  const [showMagnifier, setShowMagnifier] = useState(false);
  const [[x, y], setXY] = useState([0, 0]);
  const [[imgWidth, imgHeight], setSize] = useState([0, 0]);

  // Общая функция расчета координат для мыши и пальца
  const updatePosition = (
    clientX: number,
    clientY: number,
    elem: HTMLDivElement,
  ) => {
    const { top, left } = elem.getBoundingClientRect();
    setXY([clientX - left, clientY - top]);
  };

  // --- События для ПК (Мышь) ---
  const handleMouseEnter = (e: MouseEvent<HTMLDivElement>) => {
    const elem = e.currentTarget;
    const { width, height } = elem.getBoundingClientRect();
    setSize([width, height]);
    setShowMagnifier(true);
  };

  const handleMouseMove = (e: MouseEvent<HTMLDivElement>) => {
    const elem = e.currentTarget;
    const { top, left } = elem.getBoundingClientRect();

    // Вычисляем координаты курсора относительно картинки
    const xPos = e.pageX - left - window.scrollX;
    const yPos = e.pageY - top - window.scrollY;
    setXY([xPos, yPos]);
  };

  const handleMouseLeave = () => {
    setShowMagnifier(false);
  };

  // --- События для смартфонов (Тачскрин) ---
  const handleTouchStart = (e: React.TouchEvent<HTMLDivElement>) => {
    const elem = e.currentTarget;
    const { width, height } = elem.getBoundingClientRect();
    setSize([width, height]);
    setShowMagnifier(true);
    if (e.touches.length > 0) {
      updatePosition(
        e.touches[0].clientX,
        e.touches[0].clientY,
        e.currentTarget,
      );
    }
  };

  const handleTouchMove = (e: React.TouchEvent<HTMLDivElement>) => {
    if (e.touches.length > 0) {
      updatePosition(
        e.touches[0].clientX,
        e.touches[0].clientY,
        e.currentTarget,
      );
    }
  };

  const handleTouchLeave = () => {
    setShowMagnifier(false);
  };

  return (
    <div
      className={`relative overflow-hidden cursor-zoom-in ${className}`}
      onMouseEnter={handleMouseEnter}
      onMouseMove={handleMouseMove}
      onMouseLeave={handleMouseLeave}
      onTouchStart={handleTouchStart}
      onTouchMove={handleTouchMove}
      onTouchEnd={handleTouchLeave}
    >
      {/* Основная картинка товара */}
      <img src={src} alt={alt} className="w-auto h-full object-cover" />

      {/* Слой-лупа при наведении */}
      {showMagnifier && (
        <div
          className="pointer-events-none absolute inset-0 z-10 bg-no-repeat"
          style={{
            backgroundImage: `url('${src}')`,
            backgroundSize: `${imgWidth * zoomLevel}px ${imgHeight * zoomLevel}px`,
            // Смещаем фон так, чтобы под курсором была нужная область
            backgroundPositionX: `${-x * zoomLevel + imgWidth / 2}px`,
            backgroundPositionY: `${-y * zoomLevel + imgHeight / 2}px`,
          }}
        />
      )}
    </div>
  );
};

export default ImageMagnifier;
