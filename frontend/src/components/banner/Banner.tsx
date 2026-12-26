import Box from "@/assets/images/product/a_box.png";

type Props = {};

const Banner = (props: Props) => {
  return (
    <section className="container">
      <div className="my-3">
        <div
          className="xsm:min-h-[500px] sm:min-h-[550px] md:min-h-[320px] lg:min-h-[430px]
        xl:min-h-[500px] flex justify-center items-center"
        >
          <div className="w-full">
            <div
              className="bg-myMainColor/20 grayscale hover:grayscale-0 text-white
              grid grid-cols-1 md:grid-cols-3 gap-6 items-center rounded-3xl"
            >
              {/* first column */}
              <div
                className="md:my-0 p-4 md:p-0 md:pl-4 lg:pl-6
                xl:pr-16 2xl:pr-4 text-center md:text-start"
              >
                <h1
                  data-aos="zoom-out"
                  className="pb-1 sm:py-3 text-sm sm:text-2xl lg:text-3xl xl:text-4xl 2xl:text-6xl
                  uppercase font-bold xl:leading-snug"
                >
                  Праздничное снижение цены
                </h1>
                <p
                  data-aos="slide-right"
                  className="text-left sm:text-xl md:mt-5 md:text-md lg:text-2xl xl:text-3xl
                  2xl:text-3xl sm:leading-5 text-gray-500"
                >
                  Готовтесь к празднику заранее
                </p>
              </div>
              {/* second column */}
              <div data-aos="zoom-in" className="h-full flex items-center">
                <img
                  src={Box}
                  alt="Подарочный сертификат"
                  className="scale-150 w-[250px] md:w-[370px] mx-auto
                  drop-shadow-2xl object-cover md:ml-8 2xl:ml-[10rem]"
                />
              </div>
              {/* third column */}
              <div
                className="md:mt-0 flex flex-col justify-center gap-4
                p-4 md:pr-5 lg:pr-62xl:pr-12"
              >
                <div>
                  <p
                    data-aos="zoom-out"
                    className="text-base sm:text-xl md:text-md lg:text-xl xl:text-3xl 2xl:text-5xl
                    leading-5 text-gray-500 font-semibold italic text-center
                    md:text-end md:mb-6 md:text-white"
                  >
                    Цена
                  </p>

                  <p
                    data-aos="slide-left"
                    className="text-base sm:text-xl md:text-md xl:text-3xl 2xl:text-4xl
                    leading-5 text-gray-500 font-semibold italic text-center
                    md:text-end xl:mb-5"
                  >
                    скидка -11%
                  </p>
                </div>
                <div
                  data-aos="fade-up"
                  data-aos-offset="0"
                  className="self-center md:self-end"
                >
                  В корзину
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
};

export default Banner;
