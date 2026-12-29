import { Field, FieldLabel } from "@/components/ui/field";

import { Checkbox } from "@/components/ui/checkbox";
import { useI18nContext } from "@/i18n/i18n-react";
import { useState } from "react";

interface Props {
  handleAvailabilityChange: (value: boolean) => void;
}

const Availability = ({ handleAvailabilityChange }: Props) => {
  const { LL } = useI18nContext();

  const [isAvailable, setIsAvailable] = useState(false);

  const handleToggle = () => {
    setIsAvailable(!isAvailable);
    handleAvailabilityChange(!isAvailable);
  };

  return (
    <>
      <div className="font-semibold my-2">
        {LL.filter.availabilityTitle()}
        {/* Availability Наличие товара */}
      </div>
      <Field orientation="horizontal" className="py-1">
        <Checkbox id="availability" onCheckedChange={handleToggle} />
        <FieldLabel htmlFor="availability">
          {LL.filter.availabilityLabel()}
          {/* показать только товары в наличии */}
        </FieldLabel>
      </Field>
    </>
  );
};

export default Availability;
